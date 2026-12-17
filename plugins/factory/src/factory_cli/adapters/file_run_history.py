import json
from collections.abc import Mapping
from pathlib import Path

from factory_cli.adapters.claude_invoker import tokens_from
from factory_cli.adapters.jsonl_records import JsonlRecords
from factory_cli.domain.eval_runs import TicketFacts

ESCALATION_DECISIONS = frozenset({"tier_escalation", "escalate_to_person"})
Record = Mapping[str, object]


def dispatches_of(records: tuple[Record, ...], ticket_id: str) -> list[Record]:
    own = [r for r in records if r.get("kind") == "dispatch" and r.get("ticket") == ticket_id]
    return sorted(own, key=lambda record: int(str(record.get("retry", 0))))


def decisions_of(records: tuple[Record, ...], ticket_id: str) -> set[str]:
    return {
        str(r.get("decision"))
        for r in records
        if r.get("kind") == "decision" and r.get("artifact") == ticket_id
    }


def read_tokens(worker_log: Path) -> int | None:
    if not worker_log.exists():
        return None
    try:
        data = json.loads(worker_log.read_text(encoding="utf-8"))
    except ValueError:
        return None
    return tokens_from(data) if isinstance(data, dict) else None


def facts_for(
    change_id: str, ticket_id: str, records: tuple[Record, ...], worker_log: Path
) -> TicketFacts | None:
    dispatches = dispatches_of(records, ticket_id)
    if not dispatches:
        return None
    decisions = decisions_of(records, ticket_id)
    first = dispatches[0]
    return TicketFacts(
        change_id,
        ticket_id,
        str(first.get("model", "")),
        first.get("outcome") == "passed",
        len(dispatches) - 1,
        bool(decisions & ESCALATION_DECISIONS),
        "approve_merge" in decisions,
        read_tokens(worker_log),
    )


def ticket_ids(records: tuple[Record, ...]) -> list[str]:
    names = {str(r["ticket"]) for r in records if r.get("kind") == "dispatch" and r.get("ticket")}
    return sorted(names)


class FileRunHistory:
    def __init__(self, project_root: Path) -> None:
        self.base = project_root / ".factory"
        self.records = JsonlRecords(project_root)

    def change_ids(self) -> tuple[str, ...]:
        if not self.base.is_dir():
            return ()
        folders = (path for path in self.base.iterdir() if path.is_dir())
        return tuple(sorted(path.name for path in folders if (path / "records.jsonl").exists()))

    def tickets(self, change_id: str) -> tuple[TicketFacts, ...]:
        records = self.records.read_all(change_id)
        found = (self.facts(change_id, name, records) for name in ticket_ids(records))
        return tuple(fact for fact in found if fact is not None)

    def facts(
        self, change_id: str, ticket_id: str, records: tuple[Record, ...]
    ) -> TicketFacts | None:
        log = self.base / change_id / "05_build" / ticket_id / "worker.json"
        return facts_for(change_id, ticket_id, records, log)
