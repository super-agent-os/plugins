"""The text added to Hermes's stored user message for the current turn."""

from .protocol import json_text

MAX_CONTEXT_BYTES = 4096
MAX_CONTEXT_ITEM_BYTES = 600
MAX_CONTEXT_ITEMS = 8
HEADER = "[Context from Super Agent OS: references, not full content]"
CAPABILITIES = {
    "memory": "Memory", "artifacts": "Artifacts", "mail": "Mail",
    "data": "Data", "flow": "Flow", "meetings": "Meetings",
}
KINDS = {"page", "artifact", "memory", "mail", "project", "table", "file"}


def _line(value):
    return " ".join(value.split())


def render_context(context):
    if not context:
        return ""
    lines = []
    use = [CAPABILITIES[name] for name in context.get("use", []) if name in CAPABILITIES]
    if use:
        lines.append("Use: " + ", ".join(use))
    lines.extend(_line(value) for value in context.get("instructions", []) if isinstance(value, str) and value.strip())
    for item in context.get("items", [])[:MAX_CONTEXT_ITEMS]:
        kind = item.get("kind")
        if kind not in KINDS or len(json_text(item).encode("utf-8")) > MAX_CONTEXT_ITEM_BYTES:
            continue
        line = f'- {kind} {_line(item["id"])} "{_line(item["title"][:120])}"'
        if kind != "project" and item.get("summary"):
            line += ": " + _line(item["summary"][:280])
        lines.append(line)
    result = HEADER
    for line in lines:
        if len((result + "\n" + line).encode("utf-8")) <= MAX_CONTEXT_BYTES:
            result += "\n" + line
    return result if result != HEADER else ""
