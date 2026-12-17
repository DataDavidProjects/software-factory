import json

from factory_cli.domain.stage import Stage, folder_name
from factory_cli.domain.ticket_state import TicketRun, TicketStatus
from factory_cli.ports.run_store import RunStore


def state_file(ticket_id: str) -> str:
    return f"{folder_name(Stage.BUILD)}/{ticket_id}/state.json"


def save_ticket_run(store: RunStore, change_id: str, run: TicketRun) -> None:
    body = {
        "v": 1,
        "ticket": run.ticket_id,
        "status": run.status.value,
        "model": run.model,
        "effort": run.effort,
        "retries": run.retries,
        "branch": run.branch,
        "base": run.base,
        "worktree": run.worktree,
        "last_dispatch": run.last_dispatch,
        "last_failure_hash": run.last_failure_hash,
        "repeat_count": run.repeat_count,
        "reason": run.reason,
    }
    store.write_text(change_id, state_file(run.ticket_id), json.dumps(body, indent=2) + "\n")


def load_ticket_run(store: RunStore, change_id: str, ticket_id: str) -> TicketRun | None:
    text = store.read_text(change_id, state_file(ticket_id))
    if text is None:
        return None
    data = json.loads(text)
    return TicketRun(
        ticket_id=ticket_id,
        status=interrupted_to_pending(TicketStatus(data["status"])),
        model=data["model"],
        effort=data["effort"],
        retries=data["retries"],
        branch=data["branch"],
        base=data.get("base", ""),
        worktree=data["worktree"],
        last_dispatch=data["last_dispatch"],
        last_failure_hash=data["last_failure_hash"],
        repeat_count=data["repeat_count"],
        reason=data["reason"],
    )


def interrupted_to_pending(status: TicketStatus) -> TicketStatus:
    return TicketStatus.PENDING if status is TicketStatus.RUNNING else status
