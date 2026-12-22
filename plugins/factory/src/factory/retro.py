import subprocess
from collections import Counter
from pathlib import Path

from factory.events import read_events
from factory.tally import read_vote

Event = dict[str, object]


def count_by(events: list[Event], key: str) -> Counter[str]:
    return Counter(str(event.get(key, "")) for event in events)


def reason_of(event: Event) -> str:
    detail = event.get("detail")
    return str(detail.get("reason", "")) if isinstance(detail, dict) else ""


def wall_reasons(events: list[Event]) -> Counter[str]:
    blocks = [event for event in events if event.get("event") == "wall_block"]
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
    if slice_dir is None or not (slice_dir / "verdicts").exists():
        return ["verdicts", "  none"]
    lines = ["verdicts"]
    for round_dir in sorted((slice_dir / "verdicts").iterdir()):
        votes = [
            read_vote(round_dir, path.stem.split("-")[1])
            for path in sorted(round_dir.glob("review-*.json"))
        ]
        lines.append(f"  {round_dir.name}: " + ", ".join(vote.verdict for vote in votes))
    return lines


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


def digest(project_root: Path, slice_dir: str | None = None) -> str:
    events = read_events(project_root)
    folder = Path(slice_dir) if slice_dir else None
    sections = [
        render("events", count_by(events, "event")),
        render("wall blocks", wall_reasons(events)),
        render("tokens by role", tokens_by_role(events)),
        verdict_lines(folder),
        commit_lines(project_root, events),
    ]
    return "\n".join(line for section in sections for line in section)
