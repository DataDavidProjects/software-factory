from dataclasses import dataclass
from enum import Enum

from factory_cli.domain.rules import Rule, require_valid


class RunStatus(str, Enum):
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    PAUSED = "paused"
    STOPPED = "stopped"
    DONE = "done"


@dataclass(frozen=True)
class RunState:
    change_id: str
    status: RunStatus = RunStatus.RUNNING
    reason: str = ""

    def __post_init__(self) -> None:
        require_valid(RUN_RULES, self)

    def with_status(self, status: RunStatus, reason: str = "") -> "RunState":
        return RunState(self.change_id, status, reason)


def change_id_is_present(state: RunState) -> str | None:
    return None if state.change_id.strip() else "a run needs a change id"


def pause_names_a_reason(state: RunState) -> str | None:
    needs_reason = state.status in (RunStatus.PAUSED, RunStatus.STOPPED)
    return "a paused or stopped run needs a reason" if needs_reason and not state.reason else None


RUN_RULES: tuple[Rule[RunState], ...] = (change_id_is_present, pause_names_a_reason)
