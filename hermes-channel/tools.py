"""The structured chat tools. Schemas are also read by the stdlib tests."""

import asyncio
from concurrent.futures import TimeoutError as FutureTimeout
from hashlib import sha256
from threading import Event

from .protocol import UI_REQUEST_TIMEOUT_S, json_text, message_id

TEXT = {"type": "string"}
BOOL = {"type": "boolean"}
MAX_FORM_FIELDS = 12


def _enum(*values):
    return {"type": "string", "enum": values}


def _object(properties, *required):
    return {"type": "object", "properties": properties, "required": required}


def _array(items, **constraints):
    return {"type": "array", "items": items, **constraints}


def _schema(name, description, properties, *required):
    return {
        "name": name, "description": description,
        "parameters": _object(properties, *required),
    }


SCHEMAS = {
    schema["name"]: schema
    for schema in (
        _schema("saos_pick", "Ask the user to pick team references.", {
            "kind": _enum("artifact", "memory", "project", "mail", "table"),
            "prompt": TEXT, "query": TEXT, "multiple": BOOL,
        }, "kind", "prompt"),
        _schema("saos_form", "Collect answers in a form.", {
            "title": TEXT,
            "fields": _array(_object({
                "name": TEXT, "label": TEXT,
                "type": _enum("text", "longtext", "number", "date", "select", "boolean"),
                "options": _array(TEXT), "required": BOOL,
            }, "name", "label", "type"), maxItems=MAX_FORM_FIELDS),
            "submit_label": TEXT,
        }, "title", "fields"),
        _schema("saos_confirm", "Ask the user to confirm an action.", {
            "title": TEXT, "summary": TEXT,
            "link": _object({"url": TEXT, "title": TEXT}, "url", "title"),
            "confirm_label": TEXT, "danger": BOOL,
        }, "title", "summary", "confirm_label"),
        _schema("saos_show", "Show a team result or link.", {
            "kind": _enum("artifact", "memory", "mail_draft", "link"),
            "id": TEXT, "url": TEXT, "title": TEXT, "summary": TEXT,
            "fields": _array(_object({"label": TEXT, "value": TEXT}, "label", "value")),
        }, "kind", "title"),
        _schema("saos_steps", "Show progress. Reuse the same id to update the card.", {
            "id": TEXT, "title": TEXT,
            "steps": _array(_object({
                "label": TEXT, "state": _enum("pending", "running", "done", "failed"),
            }, "label", "state")),
        }, "id", "title", "steps"),
    )
}

_BLOCKING = {"saos_pick", "saos_form", "saos_confirm"}
_OFF_PLATFORM = {"error": "saos tools only work in the Super Agent OS chat"}


def _valid(schema, value):
    kind = schema["type"]
    if kind == "object":
        return isinstance(value, dict) and all(key in value for key in schema["required"]) and all(
            key not in value or _valid(field, value[key]) for key, field in schema["properties"].items()
        )
    if kind == "array":
        return isinstance(value, list) and all(_valid(schema["items"], item) for item in value)
    if kind == "boolean":
        return isinstance(value, bool)
    return isinstance(value, str) and ("enum" not in schema or value in schema["enum"])


def register_tools(ctx, adapters):
    from gateway.session_context import get_session_env

    def handler_for(name):
        def handler(args, session_id=None, **kwargs):
            platform = get_session_env("HERMES_SESSION_PLATFORM")
            if platform and platform != "superagentos":
                return json_text(_OFF_PLATFORM)
            thread = get_session_env("HERMES_SESSION_CHAT_ID")
            for adapter in tuple(adapters):
                route = adapter.turn_route(thread, session_id)
                if route:
                    return run_tool(adapter, route, name, args)
            return json_text(_OFF_PLATFORM)
        return handler

    for name, schema in SCHEMAS.items():
        ctx.register_tool(
            name=name, toolset="superagentos", schema=schema, handler=handler_for(name),
            check_fn=lambda: any(adapter.online for adapter in tuple(adapters)),
            default_platforms=("superagentos",),
        )


def run_tool(adapter, route, name, args, timeout_s=UI_REQUEST_TIMEOUT_S):
    if name == "saos_form" and isinstance(args.get("fields"), list) and len(args["fields"]) > MAX_FORM_FIELDS:
        return json_text({"error": "A form may have at most 12 fields."})
    if not _valid(SCHEMAS[name]["parameters"], args):
        return json_text({"error": "Check the card's required arguments and field types."})
    if not adapter.online:
        return json_text({"error": "The agent channel is offline."})

    thread, turn = route
    blocking = name in _BLOCKING
    if name == "saos_steps":
        progress_id = args.get("id")
        if not isinstance(progress_id, str) or not progress_id:
            return json_text({"error": "Provide an id for the progress card."})
        # A model-provided id can exceed the room's call id limit.
        call = f"{thread}:steps:{sha256(progress_id.encode('utf-8')).hexdigest()}"
    else:
        call = message_id()
    answered = Event()
    result = {"error": "The agent channel closed."}

    async def receive(answer):
        nonlocal result
        result = answer["result"]
        answered.set()

    async def send():
        if blocking:
            adapter.cards["ui.answer", call] = (thread, receive)
        if await adapter.emit(
            "ui.request", thread=thread, turn=turn, call=call, tool=name,
            args=args, blocking=blocking, timeout_s=timeout_s,
        ):
            return True
        adapter.cards.pop(("ui.answer", call), None)
        return False

    send_future = asyncio.run_coroutine_threadsafe(send(), adapter.loop)
    try:
        sent = send_future.result(timeout=10)
    except FutureTimeout:
        send_future.cancel()
        sent = False
    if not sent:
        return json_text({"error": "Could not send the card to the agent channel."})
    if not blocking:
        return json_text({"shown": True})
    if answered.wait(timeout_s):
        return json_text(result)

    async def retire():
        if adapter.cards.pop(("ui.answer", call), None):
            await adapter.emit("ui.retire", call=call, notice="timeout")

    asyncio.run_coroutine_threadsafe(retire(), adapter.loop)
    return json_text({"timed_out": True})
