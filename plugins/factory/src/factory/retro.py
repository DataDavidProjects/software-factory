from collections import Counter
from pathlib import Path

from factory.events import read_events


def count_by(events: list[dict[str, object]], key: str) -> Counter[str]:
    return Counter(str(event.get(key, "")) for event in events)


def reason_of(event: dict[str, object]) -> str:
    detail = event.get("detail")
    return str(detail.get("reason", "")) if isinstance(detail, dict) else ""


def wall_reasons(events: list[dict[str, object]]) -> Counter[str]:
    blocks = [event for event in events if event.get("event") == "wall_block"]
    labels = [f"{event.get('role', '')}: {reason_of(event)}" for event in blocks]
    return Counter(labels)


def render(title: str, counts: Counter[str]) -> list[str]:
    rows = [f"  {count:4d}  {name}" for name, count in counts.most_common()]
    return [title, *(rows or ["  none"])]


def digest(project_root: Path) -> str:
    events = read_events(project_root)
    sections = [
        render("events", count_by(events, "event")),
        render("roles", count_by(events, "role")),
        render("wall blocks", wall_reasons(events)),
    ]
    return "\n".join(line for section in sections for line in section)
