import json
from datetime import datetime
from pathlib import Path

Entry = dict[str, object]
TOKEN_KEYS = (
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
)


def parse_line(line: str) -> Entry | None:
    try:
        entry = json.loads(line)
    except json.JSONDecodeError:
        return None
    return entry if isinstance(entry, dict) else None


def read_entries(path: Path) -> list[Entry]:
    lines = path.read_text(encoding="utf-8").splitlines()
    parsed = [parse_line(line) for line in lines if line.strip()]
    return [entry for entry in parsed if entry is not None]


def message_of(entry: Entry) -> Entry:
    message = entry.get("message")
    return message if isinstance(message, dict) else {}


def messages_by_id(entries: list[Entry]) -> list[Entry]:
    found: dict[str, Entry] = {}
    for entry in entries:
        message = message_of(entry)
        if message.get("id") and isinstance(message.get("usage"), dict):
            found[str(message["id"])] = message
    return list(found.values())


def count(message: Entry, key: str) -> int:
    usage = message.get("usage")
    value = usage.get(key) if isinstance(usage, dict) else 0
    return value if isinstance(value, int) else 0


def total(messages: list[Entry], keys: tuple[str, ...]) -> int:
    return sum(count(message, key) for message in messages for key in keys)


def wall_ms(entries: list[Entry]) -> int:
    texts = [str(entry["timestamp"]) for entry in entries if entry.get("timestamp")]
    stamps = sorted(datetime.fromisoformat(text.replace("Z", "+00:00")) for text in texts)
    if len(stamps) < 2:
        return 0
    return int((stamps[-1] - stamps[0]).total_seconds() * 1000)


def summarize(entries: list[Entry]) -> dict[str, object]:
    messages = messages_by_id(entries)
    models = [str(message["model"]) for message in messages if message.get("model")]
    return {
        "model": models[-1] if models else None,
        "processed_tokens": total(messages, TOKEN_KEYS),
        "output_tokens": total(messages, ("output_tokens",)),
        "wall_ms": wall_ms(entries),
    }
