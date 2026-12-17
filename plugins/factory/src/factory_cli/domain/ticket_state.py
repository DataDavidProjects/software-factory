from dataclasses import dataclass, replace
from enum import Enum


class TicketStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    READY_TO_MERGE = "ready_to_merge"
    MERGE_APPROVED = "merge_approved"
    ESCALATED = "escalated"
    BLOCKED = "blocked"


TERMINAL = frozenset(
    {
        TicketStatus.READY_TO_MERGE,
        TicketStatus.MERGE_APPROVED,
        TicketStatus.ESCALATED,
        TicketStatus.BLOCKED,
    }
)
DONE = frozenset({TicketStatus.READY_TO_MERGE, TicketStatus.MERGE_APPROVED})


@dataclass(frozen=True)
class TicketRun:
    ticket_id: str
    status: TicketStatus = TicketStatus.PENDING
    model: str = ""
    effort: str = ""
    retries: int = 0
    branch: str = ""
    base: str = ""
    worktree: str = ""
    last_dispatch: str | None = None
    last_failure_hash: str = ""
    repeat_count: int = 0
    reason: str = ""
    started_at: float = 0.0

    def with_changes(self, **changes: object) -> "TicketRun":
        return replace(self, **changes)  # type: ignore[arg-type]

    @property
    def is_terminal(self) -> bool:
        return self.status in TERMINAL

    @property
    def is_done(self) -> bool:
        return self.status in DONE
