"""Hermes observes model and tool activity off the gateway loop."""

import asyncio
import logging
import math

from .protocol import MAX_TOOL_ARGS_BYTES, MAX_TOOL_RESULT_BYTES, json_text, truncate_utf8
from .tools import SCHEMAS

log = logging.getLogger(__name__)


def register_hooks(ctx, adapters):
    def observer(handler):
        def callback(session_id=None, platform=None, **payload):
            if platform and platform != "superagentos":
                return
            for adapter in tuple(adapters):
                loop = adapter.loop
                if loop is not None and not loop.is_closed():
                    loop.call_soon_threadsafe(
                        adapter.run_hook, handler, session_id, payload,
                    )
        return callback

    for name, handler in (
        ("on_stream_delta", stream_delta),
        ("on_tool_start", tool_start),
        ("post_tool_call", tool_finish),
        ("post_api_request", report_usage),
        ("on_session_reset", session_reset),
    ):
        ctx.register_hook(name, observer(handler))


async def stream_delta(adapter, route, payload):
    if payload.get("kind") == "reasoning" and payload.get("delta"):
        thread, turn = route
        await adapter.emit("reasoning.delta", thread=thread, turn=turn,
                           text=truncate_utf8(payload["delta"], 16 * 1024))


async def tool_start(adapter, route, payload):
    call = payload.get("tool_call_id")
    name = payload.get("tool_name")
    if not call or not name or name in SCHEMAS:
        return
    thread, turn = route
    args = payload.get("args", {})
    preview = truncate_utf8(json_text(args), MAX_TOOL_ARGS_BYTES)
    # Send structured args when they fit. A cut JSON string is a preview, not an object.
    fields = {"args": args} if preview == json_text(args) else {"truncated": True}
    await adapter.emit("tool.started", thread=thread, turn=turn, call=call,
                       name=name, preview=preview, **fields)


async def tool_finish(adapter, route, payload):
    call = payload.get("tool_call_id")
    if not call or payload.get("tool_name") in SCHEMAS:
        return
    result = payload.get("result")
    fields = {}
    if result is not None:
        summary = result if isinstance(result, str) else json_text(result)
        fields["summary"] = truncate_utf8(summary, MAX_TOOL_RESULT_BYTES)
        if fields["summary"] != summary:
            fields["truncated"] = True
    await adapter.emit(
        "tool.finished", call=call,
        status="ok" if payload.get("status") in (None, "ok", "success") else "error",
        duration_ms=max(0, int(payload.get("duration_ms") or 0)), **fields,
    )


def usage_fields(adapter, thread, payload):
    usage = payload.get("usage") or {}
    fields = {key: payload[key] for key in ("model", "provider") if payload.get(key)}
    data = {
        "input_tokens": usage.get("input_tokens", usage.get("prompt_tokens")),
        "output_tokens": usage.get("output_tokens", usage.get("completion_tokens")),
        "cache_read_tokens": usage.get("cache_read_tokens"),
        "context_used": usage.get("context_used", usage.get("prompt_tokens")),
        "cost_usd": usage.get("cost_usd", usage.get("estimated_cost_usd")),
        "context_limit": payload.get("context_length"),
    }
    try:
        entry = adapter.session_entry(thread)
        if entry is not None:
            for field, attr in (
                ("input_tokens", "input_tokens"), ("output_tokens", "output_tokens"),
                ("cache_read_tokens", "cache_read_tokens"), ("context_used", "last_prompt_tokens"),
                ("cost_usd", "estimated_cost_usd"),
            ):
                if data[field] is None:
                    data[field] = getattr(entry, attr, None)
    except Exception:
        log.debug("Hermes session usage fields are unavailable")
    if data["context_limit"] is None:
        try:
            from gateway.session_usage import usage_stats
            agent = adapter.gateway_runner._agent_cache[adapter.session_key(thread)][0]
            stats = usage_stats(agent)
            data["context_limit"] = stats.get("context_max", stats.get("context_length"))
        except Exception:
            log.debug("Hermes live context limit is unavailable")
    for key, value in data.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0:
            fields[key] = float(value) if key == "cost_usd" else int(value)
    return fields


async def report_usage(adapter, route, payload):
    thread, _ = route
    fields = usage_fields(adapter, thread, payload)
    if fields:
        await adapter.emit("usage", thread=thread, **fields)


async def session_reset(adapter, route, payload):
    thread, _ = route
    for (kind, call), (owner, callback) in tuple(adapter.cards.items()):
        if owner != thread:
            continue
        adapter.cards.pop((kind, call), None)
        if kind == "ui.answer":
            await callback({"result": {"error": "The agent session reset."}})
        await adapter.emit("ui.retire", call=call, notice="reset")
    await adapter.emit("thread.reset", thread=thread)
