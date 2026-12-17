from dataclasses import dataclass

from factory_cli.domain.ticket import Ticket
from factory_cli.domain.ticket_state import TicketRun
from factory_cli.ports.vcs import Vcs

WORKTREE_DIR = ".factory/worktrees"


@dataclass(frozen=True)
class BaseChoice:
    base: str | None
    escalate_reason: str


def branch_name(change_id: str, ticket_id: str) -> str:
    return f"factory/{change_id}/{ticket_id}"


def worktree_path(change_id: str, ticket_id: str) -> str:
    return f"{WORKTREE_DIR}/{change_id}-{ticket_id}"


def changed_dependencies(vcs: Vcs, deps: list[TicketRun], run_base: str) -> list[TicketRun]:
    return [dep for dep in deps if vcs.branch_changed_files(dep.branch, run_base)]


def choose_base(vcs: Vcs, ticket: Ticket, deps: list[TicketRun], run_base: str) -> BaseChoice:
    changed = changed_dependencies(vcs, deps, run_base)
    if len(changed) > 1:
        names = ", ".join(dep.ticket_id for dep in changed)
        return BaseChoice(None, f"depends on {names}, whose branches both changed files")
    if len(changed) == 1:
        return BaseChoice(changed[0].branch, "")
    return BaseChoice(run_base, "")
