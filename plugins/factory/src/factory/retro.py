import subprocess
from collections import Counter
from pathlib import Path

from factory.events import read_events

Event = dict[str, object]
BOUNDARY_EVENTS = ("slice_start", "retro_done")
WALL_EVENTS = ("wall_block", "wall_breach", "wall_breach_open")


def count_by(events: list[Event], key: str) -> Counter[str]:
    return Counter(str(event.get(key, "")) for event in events)


def reason_of(event: Event) -> str:
    detail = event.get("detail")
    return str(detail.get("reason", "")) if isinstance(detail, dict) else ""


def wall_reasons(events: list[Event]) -> Counter[str]:
    blocks = [event for event in events if event.get("event") in WALL_EVENTS]
    return Counter(f"{event.get('role', '')}: {reason_of(event)}" for event in blocks)


def number(event: Event, key: str) -> int:
    detail = event.get("detail")
    value = detail.get(key) if isinstance(detail, dict) else 0
    return value if isinstance(value, int) else 0


def tokens_by_role(events: list[Event]) -> Counter[str]:
    ended = [event for event in events if event.get("event") == "role_end"]
    totals: Counter[str] = Counter()
    for event in ended:
        totals[str(event.get("role", ""))] += number(event, "processed_tokens")
    return totals


def render(title: str, counts: Counter[str]) -> list[str]:
    rows = [f"  {count:8d}  {name}" for name, count in counts.most_common()]
    return [title, *(rows or ["  none"])]


def verdict_lines(slice_dir: Path | None) -> list[str]:
    review = slice_dir / "review-access.md" if slice_dir else None
    if review is None or not review.exists():
        return ["access review", "  none"]
    first = review.read_text(encoding="utf-8").splitlines()[:1]
    return ["access review", f"  {first[0] if first else 'empty'}"]


def commit_lines(project_root: Path, events: list[Event]) -> list[str]:
    if not events:
        return ["commits", "  none"]
    since = str(events[0]["ts"])
    done = subprocess.run(
        ["git", "log", "--since", since, "--format=  %h %s"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    return ["commits", *(done.stdout.splitlines() or ["  none"])]


MAX_FAIL_ROUNDS = 3
MAX_WALL_BLOCKS = 2


def ticket_of(event: Event) -> str:
    detail = event.get("detail")
    return str(detail.get("ticket", "")) if isinstance(detail, dict) else ""


def is_boundary(event: Event) -> bool:
    return event.get("event") in BOUNDARY_EVENTS


def current_ticket_events(events: list[Event], ticket: str) -> list[Event]:
    # Hooks do not know the ticket, so an event belongs to the last ticket that started.
    boundaries = [index for index, event in enumerate(events) if is_boundary(event)]
    own = [index for index in boundaries if ticket_of(events[index]) == ticket]
    if not own:
        return []
    later = [index for index in boundaries if index > own[-1]]
    return events[own[-1] : later[0] if later else None]


def count_of(events: list[Event], name: str) -> int:
    return sum(1 for event in events if event.get("event") == name)


def trigger_reason(events: list[Event], ticket: str) -> str:
    window = current_ticket_events(events, ticket)
    fails = count_of(window, "review_fail")
    walls = count_of(window, "wall_block") + count_of(window, "wall_breach")
    open_breaches = count_of(window, "wall_breach_open")
    if open_breaches:
        return f"{open_breaches} open breaches"
    if fails >= MAX_FAIL_ROUNDS:
        return f"{fails} FAIL rounds"
    if walls >= MAX_WALL_BLOCKS:
        return f"{walls} wall blocks"
    return ""


def ticket_lines(events: list[Event], ticket: str) -> list[str]:
    if not ticket:
        return []
    reason = trigger_reason(events, ticket)
    return [f"ticket {ticket}", f"  retro trigger: {reason or 'none'}"]


def digest(project_root: Path, slice_dir: str | None = None, ticket: str = "") -> str:
    events = read_events(project_root)
    folder = Path(slice_dir) if slice_dir else None
    sections = [
        render("events", count_by(events, "event")),
        render("wall blocks", wall_reasons(events)),
        render("tokens by role", tokens_by_role(events)),
        verdict_lines(folder),
        commit_lines(project_root, events),
        ticket_lines(events, ticket),
    ]
    return "\n".join(line for section in sections for line in section)
