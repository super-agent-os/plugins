"""Hermes gateway platform for the Super Agent OS agent channel protocol."""

import asyncio
import json
import logging
import mimetypes
import re
from dataclasses import fields
from os import fstat
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from weakref import WeakSet

import aiohttp
from websockets.asyncio.client import connect as connect_ws
from websockets.exceptions import ConnectionClosed, InvalidHandshake, InvalidStatus

from gateway.config import Platform
from gateway.platform_registry import PlatformEntry
from gateway.platforms._shared import extra_or_secret, seed_extra_from_env
from gateway.platforms.base import BasePlatformAdapter, SendResult, cache_image_from_url, cache_media_bytes_async
from gateway.platforms.event import MessageEvent, MessageType, ProcessingOutcome
from hermes_cli.commands import COMMAND_REGISTRY

from . import protocol as wire
from .context import render_context
from .hint import PLATFORM_HINT
from .hooks import register_hooks
from .tools import register_tools

log = logging.getLogger(__name__)
PLATFORM = "superagentos"
TOKEN_ENV = "SUPERAGENTOS_CHANNEL_TOKEN"
URL_ENV = "SUPERAGENTOS_CHANNEL_URL"
ENV = ((TOKEN_ENV, "token", None), (URL_ENV, "url", None))
UPLOAD_TIMEOUT = aiohttp.ClientTimeout(total=30)
RELAY_TYPES = {"message.create", "command.invoke", "thread.open", "turn.cancel",
               "clarify.answer", "approval.answer", "ui.answer"}
MEDIA_TYPES = {"image": MessageType.PHOTO, "video": MessageType.VIDEO,
               "audio": MessageType.AUDIO}
DEFAULT_CURSOR = " ▉"
TOKEN = re.compile(r"sac_[A-Za-z0-9_-]{43}")
MAX_PENDING_STREAM_FRAMES = 64


class PrivateTransportLogger(logging.LoggerAdapter):
    def log(self, level, msg, *args, **kwargs):
        # Even exception text can include remote headers or a close payload.
        self.logger.log(level, "Agent channel WebSocket event")


class DirectConnection(connect_ws):
    def process_redirect(self, exc):
        # The bearer credential is bound to the operator's configured origin.
        return exc


def _configured(config):
    token = extra_or_secret(config.extra, "token", TOKEN_ENV, "")
    url = extra_or_secret(config.extra, "url", URL_ENV, "")
    try:
        parts = urlsplit(url)
        local = parts.hostname in {"localhost", "127.0.0.1", "::1"}
        safe_scheme = parts.scheme == "wss" or (local and parts.scheme == "ws")
        valid = (safe_scheme and parts.hostname and parts.username is None and
                 parts.password is None and not parts.query and not parts.fragment and
                 parts.path.endswith("/v1/channels/connect"))
    except ValueError:
        return "", ""
    return (token, url) if isinstance(token, str) and TOKEN.fullmatch(token) and valid else ("", "")


def _env_enablement():
    seed = seed_extra_from_env(ENV)
    if "token" in seed and "url" in seed:
        # The room verifies the team member before relaying an inbound message.
        seed["allow_from"] = ["*"]
        return seed
    return None


def _is_configured(config):
    return bool(_configured(config)[0])


def command_list():
    commands = [
        {"name": command.name, "description": command.description,
         "args_hint": command.args_hint or "", "subcommands": list(command.subcommands or ())}
        for command in COMMAND_REGISTRY if not command.cli_only
    ][:wire.MAX_COMMANDS]
    while len(wire.json_text(commands).encode("utf-8")) > wire.MAX_FRAME_BYTES - 256:
        commands.pop()
    return commands


def register(ctx):
    adapters = WeakSet()

    def factory(config):
        adapter = Adapter(config)
        adapters.add(adapter)
        return adapter

    supported = {field.name for field in fields(PlatformEntry)}
    optional = {
        "env_enablement_fn": _env_enablement, "is_connected": _is_configured,
        "platform_hint": PLATFORM_HINT, "max_message_length": wire.MAX_MESSAGE_CHARS,
        "display_overrides": {"show_reasoning": False, "tool_progress": "off"},
        "env_enable_credentials": (TOKEN_ENV, URL_ENV),
    }
    ctx.register_platform(
        name=PLATFORM, label="Super Agent OS", adapter_factory=factory,
        check_fn=lambda: True, validate_config=_is_configured,
        required_env=[TOKEN_ENV, URL_ENV],
        **{key: value for key, value in optional.items() if key in supported},
    )
    register_hooks(ctx, adapters)
    register_tools(ctx, adapters)


class Adapter(BasePlatformAdapter):
    MAX_MESSAGE_LENGTH = wire.MAX_MESSAGE_CHARS
    REQUIRES_EDIT_FINALIZE = True
    supports_status_text = True
    supports_async_delivery = False

    def __init__(self, config):
        super().__init__(config, Platform(PLATFORM))
        self.token, self.url = _configured(config)
        self.socket = None
        self.http = None
        self.loop = None
        self.reader = None
        self.online = False
        self.cursor = None
        self.dedupe = wire.Dedupe()
        self.sources = {}
        self.turns = {}
        self.cards = {}
        self.streams = {}
        self.finalized = {}
        self.pending_stream_frames = {}
        self.send_lock = asyncio.Lock()
        self.next_send = 0.0
        self.hook_tasks = set()
        self.streaming_cursor = DEFAULT_CURSOR
        self.capabilities = wire.CAPABILITIES

    @property
    def headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    @property
    def files_url(self):
        parts = urlsplit(self.url)
        scheme = "https" if parts.scheme == "wss" else "http"
        return urlunsplit((scheme, parts.netloc, parts.path.removesuffix("connect") + "files", "", ""))

    async def _open(self):
        socket = await DirectConnection(
            self.url, additional_headers=self.headers, proxy=None,
            max_size=wire.MAX_FRAME_BYTES, open_timeout=10, close_timeout=2,
            logger=PrivateTransportLogger(logging.getLogger("websockets.client"), {}),
        )
        self.socket = socket
        await socket.send(wire.encode(wire.frame(
            "hello", protocol=1, adapter={"name": "hermes", "version": wire.VERSION},
            capabilities=self.capabilities,
            resume={"seq": self.cursor} if self.cursor is not None else None,
        )))
        ready = wire.decode(await asyncio.wait_for(socket.recv(), 10))
        if ready["t"] != "ready":
            raise ValueError("Expected an agent channel ready frame")
        async with self.send_lock:
            self.online = True
            for message, (_, encoded) in tuple(self.pending_stream_frames.items()):
                if not await self._write_frame(encoded):
                    raise OSError("Agent channel disconnected while restoring a reply")
                del self.pending_stream_frames[message]
        self._mark_connected()
        await self.emit("commands.list", commands=command_list())

    def _record_failure(self, exc):
        if isinstance(exc, ConnectionClosed) and exc.rcvd is not None:
            code = exc.rcvd.code
        elif isinstance(exc, ConnectionClosed) and exc.sent is not None and exc.sent.code == 1009:
            code = 4413
        elif isinstance(exc, InvalidStatus):
            code = {401: 4401, 403: 4403, 429: 4429}.get(exc.response.status_code)
        else:
            code = 4400 if isinstance(exc, ValueError) else None
        reason, final = wire.CLOSE.get(code, ("channel_disconnected", False))
        self._set_fatal_error(reason, reason.replace("_", " "), retryable=not final)
        return final

    async def _close_socket(self):
        self.online = False
        socket, self.socket = self.socket, None
        if socket is not None:
            await socket.close()

    async def connect(self, *, is_reconnect=False):
        if not self.token:
            self._set_fatal_error("channel_config", "Set both agent channel environment values.", retryable=False)
            return False
        from hermes_cli.config import load_config
        config = load_config()
        self.streaming_cursor = (config.get("streaming") or {}).get("cursor", DEFAULT_CURSOR)
        reasoning_enabled = (config.get("plugins") or {}).get("stream_reasoning_deltas")
        self.capabilities = [cap for cap in wire.CAPABILITIES if cap != "reasoning" or reasoning_enabled]
        if not self._acquire_platform_lock(PLATFORM, self.token, "Agent channel token"):
            return False
        self.loop = asyncio.get_running_loop()
        self.http = aiohttp.ClientSession(timeout=UPLOAD_TIMEOUT)
        try:
            await self._open()
        except (ConnectionClosed, InvalidHandshake, OSError, ValueError, asyncio.TimeoutError) as exc:
            self._record_failure(exc)
            await self.disconnect()
            return False
        except asyncio.CancelledError:
            await self.disconnect()
            raise
        self.reader = asyncio.create_task(self._read())
        return True

    async def disconnect(self):
        reader, self.reader = self.reader, None
        if reader is not None and reader is not asyncio.current_task():
            reader.cancel()
            await asyncio.gather(reader, return_exceptions=True)
        await self._close_socket()
        self.pending_stream_frames.clear()
        for (kind, _), (_, callback) in tuple(self.cards.items()):
            if kind == "ui.answer":
                await callback({"result": {"error": "The agent channel closed."}})
        self.cards.clear()
        for task in self.hook_tasks:
            task.cancel()
        if self.http is not None:
            await self.http.close()
            self.http = None
        self._release_platform_lock()
        self._mark_disconnected()

    async def _read(self):
        attempt = 0
        while True:
            try:
                if self.socket is None:
                    await asyncio.sleep(wire.backoff(attempt))
                    attempt += 1
                    await self._open()
                    attempt = 0
                while True:
                    try:
                        raw = await asyncio.wait_for(self.socket.recv(), 30)
                    except asyncio.TimeoutError:
                        await self.socket.send(wire.encode(wire.frame("ping")))
                        try:
                            raw = await asyncio.wait_for(self.socket.recv(), 60)
                        except asyncio.TimeoutError as exc:
                            raise OSError("Agent channel timed out") from exc
                    await self.receive(wire.decode(raw))
            except (ConnectionClosed, InvalidHandshake, OSError, ValueError, asyncio.TimeoutError) as exc:
                await self._close_socket()
                if self._record_failure(exc):
                    self.pending_stream_frames.clear()
                    await self._notify_fatal_error()
                    return
                # Hermes's general reconnect watcher uses 30–300s and rebuilds the adapter.
                # Resume on this reader so in-flight turns, the cursor and the dedupe ring survive.
                log.info("Agent channel disconnected. Reconnecting.")

    async def _write_frame(self, encoded):
        socket = self.socket
        if not self.online or socket is None:
            return False
        await asyncio.sleep(max(0, self.next_send - self.loop.time()))
        if not self.online or self.socket is not socket:
            return False
        try:
            await socket.send(encoded)
        except (ConnectionClosed, OSError):
            return False
        self.next_send = self.loop.time() + 1 / 30
        return True

    async def emit(self, frame_type, **fields):
        fields.setdefault("id", wire.message_id())
        try:
            encoded = wire.encode(wire.frame(frame_type, **fields))
        except (ValueError, TypeError):
            log.warning("Could not encode an agent channel frame")
            return False
        async with self.send_lock:
            if await self._write_frame(encoded):
                return True
            if (frame_type not in ("message.edit", "message.final") or self.reader is None
                    or self.reader.done() or not self.fatal_error_retryable):
                return False
            message = fields["message"]
            final = frame_type == "message.final"
            pending = self.pending_stream_frames.get(message)
            if pending is None and len(self.pending_stream_frames) >= MAX_PENDING_STREAM_FRAMES:
                log.warning("Agent channel reply buffer is full")
                return False
            # A final includes the full reply and supersedes any buffered edit.
            if final or pending is None or not pending[0]:
                self.pending_stream_frames[message] = (final, encoded)
            return True

    async def receive(self, frame):
        kind = frame["t"]
        if kind == "ping":
            await self.emit("pong")
        elif kind == "error":
            log.warning("The room refused an agent channel frame")
        elif kind in RELAY_TYPES:
            seq = frame.get("seq")
            if type(seq) is not int or seq < 0:
                raise ValueError("Invalid relay sequence")
            frame_id = frame.get("id")
            if frame_id not in self.dedupe:
                try:
                    await self._dispatch(frame)
                except (KeyError, TypeError, AttributeError) as exc:
                    raise ValueError("Malformed room relay") from exc
                self.dedupe.remember(frame_id)
            ack = max(seq, self.cursor or 0)
            if await self.emit("ack", seq=ack):
                self.cursor = ack

    async def _dispatch(self, frame):
        kind = frame["t"]
        if kind.endswith(".answer"):
            card = self.cards.pop((kind, frame.get("call")), None)
            if card:
                _, callback = card
                try:
                    await callback(frame)
                except Exception:
                    log.warning("Hermes could not apply an agent channel card answer")
            return
        thread = frame.get("thread")
        if not isinstance(thread, str) or not wire.THREAD_ID.fullmatch(thread):
            raise ValueError("Invalid thread")
        if kind == "thread.open":
            return
        if kind == "turn.cancel":
            source = self.sources.get(thread)
            if source:
                await self.handle_message(MessageEvent(text="/stop", message_type=MessageType.COMMAND, source=source))
            return
        sender = frame.get("user") or {}
        turn = frame.get("id")
        if not isinstance(turn, str) or not wire.MESSAGE_ID.fullmatch(turn) or not sender.get("id"):
            raise ValueError("Invalid user message identity")
        source = self.build_source(
            chat_id=thread, chat_type="dm", user_id=sender["id"], user_name=sender.get("name"),
            # Authorize only this room-relayed sender. Hermes's other platforms retain their own policies.
            role_authorized=True,
        )
        self.sources[thread] = source
        if kind == "command.invoke":
            text = f'/{frame["name"]} {frame["args"]}'.rstrip()
        else:
            text = frame.get("text", "")
        media = []
        attachments = frame.get("attachments") or []
        try:
            if len(attachments) > wire.MAX_ATTACHMENTS:
                raise ValueError("Too many attachments")
            for file in attachments:
                media.append(await self._download(file))
        except (ValueError, OSError, aiohttp.ClientError, asyncio.TimeoutError):
            log.warning("Could not cache an agent channel attachment")
            await self.send(thread, "I couldn't open an attachment. Attach it again and resend the message.", reply_to=turn)
            return
        message_type = MessageType.COMMAND if kind == "command.invoke" else MessageType.TEXT
        if media:
            message_type = MEDIA_TYPES.get(media[0].kind, MessageType.DOCUMENT)
        await self.handle_message(MessageEvent(
            text=text, message_type=message_type, source=source, message_id=turn,
            reply_to_message_id=frame.get("reply_to"),
            media_urls=[str(attachment.path) for attachment in media],
            media_types=[attachment.media_type for attachment in media],
            media_filenames=[file["name"] for file in attachments],
            channel_context=render_context(frame.get("context")) or None,
        ))

    async def _download(self, file):
        file_id, kind, size = file.get("id"), file.get("kind"), file.get("bytes")
        cap = wire.MAX_FILE_BYTES.get(kind, 0)
        if (not isinstance(file_id, str) or not wire.FILE_ID.fullmatch(file_id) or
                type(size) is not int or not 0 < size <= cap):
            raise ValueError("Invalid attachment reference")
        async with self.http.get(
            f"{self.files_url}/{file_id}", headers=self.headers, allow_redirects=False,
        ) as response:
            if response.status != 200:
                raise ValueError("Agent channel file is unavailable")
            data = bytearray()
            async for chunk in response.content.iter_chunked(64 * 1024):
                data.extend(chunk)
                if len(data) > size:
                    raise ValueError("Agent channel attachment is larger than declared")
        if len(data) != size:
            raise ValueError("Agent channel attachment is smaller than declared")
        cached = await cache_media_bytes_async(bytes(data), filename=file["name"], mime_type=file["mime"])
        if cached is None:
            raise ValueError("Hermes rejected the attachment")
        return cached

    async def _attachment(self, chat_id, file_path, caption, reply_to, metadata, file_name=None):
        if self.http is None or not self.online:
            return SendResult(False, error="Agent channel is offline.")
        try:
            path = self.validate_media_delivery_path(file_path, session_key=self.session_key(chat_id) or "")
            if path is None:
                return SendResult(False, error="Hermes refused the media path.")
            path = Path(path)
            filename = file_name or path.name
            if (not 0 < len(filename) <= 200 or
                    any(ord(char) < 32 or char in "/\\" for char in filename)):
                return SendResult(False, error="The agent channel refused the filename.")
            mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
            headers = {**self.headers, "content-type": mime, "x-file-name": filename}
            with path.open("rb") as body:
                size = fstat(body.fileno()).st_size
                if not 0 < size <= wire.MAX_UPLOAD_BYTES:
                    return SendResult(False, error="Agent channel uploads may be at most 25 MiB.")
                async with self.http.post(
                    self.files_url, params={"thread": chat_id}, data=body, headers=headers, allow_redirects=False,
                ) as response:
                    if not 200 <= response.status < 300:
                        return SendResult(False, error=f"The agent channel refused the upload ({response.status}).")
                    raw = bytearray()
                    async for chunk in response.content.iter_chunked(4096):
                        raw.extend(chunk)
                        if len(raw) > wire.MAX_FRAME_BYTES:
                            raise ValueError("Oversized upload receipt")
                    ref = json.loads(raw)
            if not wire.FILE_ID.fullmatch(ref.get("id", "")) or ref.get("bytes") != size:
                raise ValueError("Upload did not return a file reference")
            ref = {key: ref[key] for key in ("id", "kind", "name", "mime", "bytes")}
        except (OSError, ValueError, KeyError, AttributeError, TypeError, aiohttp.ClientError, asyncio.TimeoutError):
            return SendResult(False, error="Could not upload the agent channel attachment.")
        return await self._send(chat_id, caption or "", reply_to, metadata, [ref])

    async def send_image_file(self, chat_id, image_path, caption=None, reply_to=None, metadata=None, **kwargs):
        return await self._attachment(chat_id, image_path, caption, reply_to, metadata)

    async def send_video(self, chat_id, video_path, caption=None, reply_to=None, metadata=None, **kwargs):
        return await self._attachment(chat_id, video_path, caption, reply_to, metadata)

    async def send_voice(self, chat_id, audio_path, caption=None, reply_to=None, metadata=None, **kwargs):
        return await self._attachment(chat_id, audio_path, caption, reply_to, metadata)

    async def send_document(self, chat_id, file_path, caption=None, file_name=None, reply_to=None, metadata=None, **kwargs):
        return await self._attachment(chat_id, file_path, caption, reply_to, metadata, file_name)

    async def send_image(self, chat_id, image_url, caption=None, reply_to=None, metadata=None):
        url_path = urlsplit(image_url).path
        ext = Path(url_path).suffix.lower()
        if ext not in {".png", ".jpeg", ".jpg", ".gif", ".webp", ".avif"}:
            ext = ".jpg"
        try:
            path = await cache_image_from_url(image_url, ext=ext, retries=0)
        except Exception:
            log.debug("Hermes could not cache the outbound image")
            return SendResult(False, error="Hermes could not download the image.")
        return await self._attachment(chat_id, path, caption, reply_to, metadata)

    def _clean_text(self, content):
        cursor = self.streaming_cursor
        if cursor and content.endswith(cursor):
            content = content[:-len(cursor)]
        # The Worker counts UTF-16 code units, and JSON escaping can expand control characters.
        text = content.encode("utf-16-le", errors="replace")[:2 * wire.MAX_MESSAGE_CHARS]
        text = text.decode("utf-16-le", errors="ignore")
        while len(wire.json_text(text).encode("utf-8")) > wire.MAX_FRAME_BYTES - 1024:
            text = text[:len(text) * 3 // 4]
        return text if text == content else text[:-1] + "…"

    def _turn(self, thread, reply_to=None, metadata=None):
        candidate = (metadata or {}).get("reply_to_message_id") or reply_to
        if isinstance(candidate, str) and wire.MESSAGE_ID.fullmatch(candidate):
            return candidate
        return self.turns.get(thread)

    async def _send(self, chat_id, content, reply_to, metadata, attachments):
        turn = self._turn(chat_id, reply_to, metadata)
        if not turn:
            return SendResult(False, error="There is no incoming agent channel message to answer.")
        stream = bool((metadata or {}).get("expect_edits")) and not attachments
        msg = wire.message_id()
        text = self._clean_text(content)
        sent = await self.emit(
            "message.create", id=msg, thread=chat_id, turn=turn,
            text=text, stream=stream, attachments=attachments,
        )
        if sent and stream:
            self.streams[msg] = (turn, text)
        return SendResult(sent, message_id=msg if sent else None, error=None if sent else "Agent channel is offline.")

    async def send(self, chat_id, content, reply_to=None, metadata=None):
        return await self._send(chat_id, content, reply_to, metadata, [])

    async def edit_message(self, chat_id, message_id, content, *, finalize=False):
        text = self._clean_text(content)
        if finalize:
            sent = await self._finalize(message_id, text, "success")
        else:
            sent = await self.emit("message.edit", message=message_id, text=text)
        if sent and not finalize and message_id in self.streams:
            turn, _ = self.streams[message_id]
            self.streams[message_id] = (turn, text)
        return SendResult(sent, message_id=message_id, error=None if sent else "Agent channel is offline.")

    async def _finalize(self, message, text, outcome):
        # Hermes may finalize the same stream twice when its last chunk carried media.
        if self.finalized.get(message) == (text, outcome):
            return True
        if not await self.emit("message.final", message=message, text=text, outcome=outcome):
            return False
        self.streams.pop(message, None)
        self.finalized[message] = (text, outcome)
        if len(self.finalized) > wire.MAX_DEDUPE_IDS:
            self.finalized.pop(next(iter(self.finalized)))
        return True

    async def delete_message(self, chat_id, message_id):
        sent = await self.emit("message.delete", message=message_id)
        if sent:
            self.streams.pop(message_id, None)
        return sent

    async def send_typing(self, chat_id, metadata=None):
        status = getattr(self, "_status_text", {}).get(chat_id)
        fields = {"text": status} if status else {}
        await self.emit("status", thread=chat_id, state="typing", **fields)

    async def stop_typing(self, chat_id, metadata=None):
        await self.emit("status", thread=chat_id, state="idle")

    async def get_chat_info(self, chat_id):
        return {"name": "Super Agent OS", "type": "dm", "chat_id": chat_id}

    def format_tool_event(self, event, *, mode="all", preview_max_len=40):
        # The tool lifecycle hooks send structured cards instead.
        return None

    async def on_processing_start(self, event):
        if event.message_id:
            self.turns[event.source.chat_id] = event.message_id
            await self.emit("reaction.add", message=event.message_id, emoji=":eyes:")

    async def on_processing_complete(self, event, outcome):
        turn = event.message_id
        if not turn:
            return
        for message, (owner, text) in tuple(self.streams.items()):
            if owner == turn:
                if not await self._finalize(message, text, outcome.value):
                    self.streams.pop(message, None)
        await self.emit("reaction.remove", message=turn, emoji=":eyes:")
        if outcome != ProcessingOutcome.CANCELLED:
            emoji = ":white_check_mark:" if outcome == ProcessingOutcome.SUCCESS else ":x:"
            await self.emit("reaction.add", message=turn, emoji=emoji)

    def session_key(self, thread):
        source = self.sources.get(thread)
        return self._source_session_key(source) if source else None

    def session_entry(self, thread):
        key = self.session_key(thread)
        try:
            return self._session_store.lookup_by_session_key(key) if key else None
        except Exception:
            log.debug("Hermes session entry is unavailable")
            return None

    def turn_route(self, thread, session_id):
        if thread in self.turns:
            return thread, self.turns[thread]
        if session_id:
            for candidate, turn in tuple(self.turns.items()):
                entry = self.session_entry(candidate)
                if entry is not None and entry.session_id == session_id:
                    return candidate, turn
        return None

    def run_hook(self, handler, session_id, payload):
        route = self.turn_route(None, session_id)
        if route is None and payload.get("session_key"):
            route = next(((thread, turn) for thread, turn in self.turns.items()
                          if self.session_key(thread) == payload["session_key"]), None)
        if route is None:
            return

        async def run():
            try:
                await handler(self, route, payload)
            except Exception:
                log.debug("Hermes hook %s could not send a channel frame", handler.__name__)

        task = self.loop.create_task(run())
        self.hook_tasks.add(task)
        task.add_done_callback(self.hook_tasks.discard)

    async def _card(self, chat_id, call, response, callback, **fields):
        turn = self.turns.get(chat_id)
        if turn is None:
            return SendResult(False, error="There is no active agent channel turn.")
        key = (response, call)
        self.cards[key] = (chat_id, callback)
        sent = await self.emit(response.replace(".answer", ".request"), thread=chat_id, turn=turn, call=call, **fields)
        if not sent:
            self.cards.pop(key, None)
        return SendResult(sent, message_id=call if sent else None, error=None if sent else "Agent channel is offline.")

    async def send_clarify(self, chat_id, question, choices, clarify_id, session_key, metadata=None):
        from approval import clarify_gateway
        entry = clarify_gateway.get_pending(clarify_id)
        multi = bool(getattr(entry, "multi_select", False))
        choices = list(choices or ())

        async def answer(frame):
            values = frame.get("values", [])
            text = frame.get("text")
            if text:
                clarify_gateway.resolve_gateway_clarify(clarify_id, text)
            elif not values or (values == ["other"] and "other" not in choices):
                clarify_gateway.mark_awaiting_text(clarify_id)
            elif all(value in choices for value in values):
                clarify_gateway.resolve_gateway_clarify(clarify_id, json.dumps(values) if multi else values[0])

        return await self._card(chat_id, clarify_id, "clarify.answer", answer,
                                question=question, choices=choices, multi=multi,
                                allow_other=True, kind="question")

    async def retire_clarify_card(self, clarify_id, notice):
        self.cards.pop(("clarify.answer", clarify_id), None)
        await self.emit("ui.retire", call=clarify_id, notice=notice)

    async def _send_exec_approval_prompt(self, prompt):
        from approval.gate import resolve_gateway_approval_card
        call = prompt.request_id or wire.message_id()
        actions = [{"label": label, "choice": choice, "style": style} for label, choice, style in prompt.actions]

        async def answer(frame):
            if frame.get("choice") in prompt.choices:
                source = self.sources.get(prompt.chat_id)
                resolve_gateway_approval_card(
                    prompt.session_key, frame["choice"], prompt.request_id,
                    actor_id=source.user_id if source else None, extra=self.config.extra,
                )

        return await self._card(prompt.chat_id, call, "approval.answer", answer,
                                kind="exec", title=prompt.text, command=prompt.command, actions=actions)

    async def send_slash_confirm(self, chat_id, title, message, session_key, confirm_id, metadata=None):
        from approval.slash_confirm import resolve
        choices = {"once": "Run once", "always": "Always", "cancel": "Cancel"}
        turn = self.turns.get(chat_id)

        async def answer(frame):
            if frame.get("choice") in choices:
                result = await resolve(session_key, confirm_id, frame["choice"])
                if result:
                    await self.send(chat_id, result, reply_to=turn)

        return await self._card(
            chat_id, confirm_id, "approval.answer", answer, kind="slash", title=title, command=message,
            actions=[{"label": label, "choice": choice, "style": "danger" if choice == "cancel" else ""}
                     for choice, label in choices.items()],
        )

    async def _picker(self, chat_id, kind, question, choices, callback):
        call = wire.message_id()
        turn = self.turns.get(chat_id)

        async def answer(frame):
            values = frame.get("values", [])
            if len(values) == 1 and values[0] in choices:
                result = await callback(chat_id, *choices[values[0]])
                if result:
                    await self.send(chat_id, result, reply_to=turn)

        if not choices:
            return SendResult(False, error="No choices are available.")
        return await self._card(chat_id, call, "clarify.answer", answer, question=question,
                                choices=list(choices), multi=False, allow_other=False, kind=kind)

    async def send_choice_picker(self, chat_id, title, choices, session_key, on_choice_selected, metadata=None):
        return await self._picker(
            chat_id, "choice", title, {choice["label"]: (choice["value"],) for choice in choices},
            on_choice_selected,
        )

    async def send_model_picker(self, chat_id, providers, current_model, current_provider,
                                session_key, on_model_selected, metadata=None):
        choices = {}
        for provider in providers:
            for model in provider.get("models", []):
                label = f'{provider["name"]} · {model}'
                choices[label] = (model, provider["slug"])
                if len(choices) >= wire.MAX_COMMANDS:
                    break
            if len(choices) >= wire.MAX_COMMANDS:
                break
        return await self._picker(chat_id, "model", f"Choose a model. Current model is {current_model}.",
                                  choices, on_model_selected)
