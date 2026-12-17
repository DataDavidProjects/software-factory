from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


@dataclass
class Counts:
    dispatches: int = 0
    retries: int = 0
    rejections: int = 0
    escalations: int = 0
    seconds: float = 0.0


def seconds_between(start: object, end: object) -> float:
    if not isinstance(start, str) or not isinstance(end, str):
        return 0.0
    first = datetime.strptime(start, TIME_FORMAT)
    return (datetime.strptime(end, TIME_FORMAT) - first).total_seconds()


def add_dispatch(counts: Counts, record: Mapping[str, object]) -> None:
    counts.dispatches += 1
    counts.retries += 1 if int(str(record.get("retry", 0))) > 0 else 0
    counts.seconds += seconds_between(record.get("started_at"), record.get("ended_at"))


def add_decision(counts: Counts, record: Mapping[str, object]) -> None:
    decision = record.get("decision")
    counts.rejections += 1 if decision == "reject" else 0
    counts.escalations += 1 if decision == "escalate_to_person" else 0


def per_stage_and_ticket(
    records: Sequence[Mapping[str, object]],
) -> tuple[dict[str, Counts], dict[str, Counts]]:
    stages: dict[str, Counts] = defaultdict(Counts)
    tickets: dict[str, Counts] = defaultdict(Counts)
    for record in records:
        if record.get("kind") == "dispatch":
            add_dispatch(stages[str(record["stage"])], record)
            add_dispatch(tickets[str(record["ticket"])], record)
        if record.get("kind") == "decision":
            stage = "plan" if record.get("artifact") == "01_plan" else "build"
            add_decision(stages[stage], record)
            add_decision(tickets[str(record.get("artifact"))], record)
    return dict(stages), dict(tickets)


def render_counts(title: str, rows: Mapping[str, Counts]) -> list[str]:
    lines = [title]
    for name in sorted(rows):
        c = rows[name]
        lines.append(
            f"  {name}: dispatches {c.dispatches}, retries {c.retries}, "
            f"rejections {c.rejections}, escalations {c.escalations}, wall {c.seconds:.0f}s"
        )
    return lines


def build_report(records: Sequence[Mapping[str, object]]) -> str:
    stages, tickets = per_stage_and_ticket(records)
    lines = render_counts("per stage", stages) + render_counts("per ticket", tickets)
    return "\n".join(lines)
