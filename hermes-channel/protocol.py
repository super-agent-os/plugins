"""Wire constants mirrored from packages/policy/src/channel-protocol.ts."""

import json
import random
import re
import secrets
import time
from collections import deque

VERSION = "1.0.0"
CLOSE = {
    4400: ("channel_invalid_message", True),
    4401: ("channel_unauthorized", True),
    4403: ("channel_forbidden", True),
    4408: ("channel_idle", False),
    4409: ("channel_session_expired", False),
    4413: ("channel_frame_too_large", True),
    4429: ("channel_capacity", False),
    4430: ("channel_flooding", False),
    4440: ("channel_replaced", True),
    4453: ("channel_revoked", True),
}
CAPABILITIES = [
    "streaming", "reasoning", "tools", "reactions", "attachments",
    "clarify", "approval", "commands", "usage", "ui",
]
MAX_FRAME_BYTES = 64 * 1024
MAX_MESSAGE_CHARS = 32000
MAX_ATTACHMENTS = 10
MAX_FILE_BYTES = {"image": 10 << 20, "video": 100 << 20, "file": 25 << 20}
MAX_UPLOAD_BYTES = 25 << 20
MAX_COMMANDS = 200
MAX_DEDUPE_IDS = 500
MAX_TOOL_ARGS_BYTES = 2048
MAX_TOOL_RESULT_BYTES = 1024
UI_REQUEST_TIMEOUT_S = 300
FILE_ID = re.compile(r"fl_[0-9a-f]{32}")
THREAD_ID = re.compile(r"th_[0-7][0-9A-HJKMNP-TV-Z]{25}")
MESSAGE_ID = re.compile(r"m_[0-7][0-9A-HJKMNP-TV-Z]{25}")
_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def message_id():
    value = (int(time.time() * 1000) << 80) | secrets.randbits(80)
    return "m_" + "".join(_ALPHABET[(value >> bit) & 31] for bit in range(125, -1, -5))


def frame(frame_type, **fields):
    return {"v": 1, "t": frame_type, **fields}


def json_text(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def encode(value):
    wire = json_text(value)
    if len(wire.encode("utf-8")) > MAX_FRAME_BYTES:
        raise ValueError("Agent channel frame exceeds 64 KiB")
    return wire


def decode(wire):
    if not isinstance(wire, str) or len(wire.encode("utf-8")) > MAX_FRAME_BYTES:
        raise ValueError("Expected a bounded JSON text frame")
    value = json.loads(wire)
    if not isinstance(value, dict) or value.get("v") != 1 or not isinstance(value.get("t"), str):
        raise ValueError("Invalid agent channel frame")
    return value


def backoff(attempt, jitter=random.uniform):
    base = 2 ** min(attempt, 6)
    return max(1.0, min(60.0, base * jitter(0.75, 1.25)))


def truncate_utf8(text, limit):
    return text.encode("utf-8")[:limit].decode("utf-8", errors="ignore")


class Dedupe:
    def __init__(self):
        self.ids = deque(maxlen=MAX_DEDUPE_IDS)

    def __contains__(self, frame_id):
        return frame_id in self.ids

    def remember(self, frame_id):
        if frame_id and frame_id not in self:
            self.ids.append(frame_id)
