from dataclasses import dataclass
from enum import Enum

from factory_cli.domain.rules import Rule, require_valid
from factory_cli.domain.stage import Stage


class Outcome(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    LOST = "lost"
    ESCALATED = "escalated"


@dataclass(frozen=True)
class Dispatch:
    id: str
    stage: Stage
    ticket_id: str
    agent: str
    model: str
    effort: str
    started_at: str
    ended_at: str | None
    outcome: Outcome | None
    retry: int = 0
    origin: str | None = None

    def __post_init__(self) -> None:
        require_valid(DISPATCH_RULES, self)


def retry_is_not_negative(dispatch: Dispatch) -> str | None:
    return None if dispatch.retry >= 0 else "retry number cannot be negative"


def retry_has_an_origin(dispatch: Dispatch) -> str | None:
    needs_origin = dispatch.retry > 0 and dispatch.origin is None
    return "a retry must link the earlier dispatch" if needs_origin else None


def finished_dispatch_has_an_outcome(dispatch: Dispatch) -> str | None:
    ended_without_outcome = dispatch.ended_at is not None and dispatch.outcome is None
    return "an ended dispatch needs an outcome" if ended_without_outcome else None


DISPATCH_RULES: tuple[Rule[Dispatch], ...] = (
    retry_is_not_negative,
    retry_has_an_origin,
    finished_dispatch_has_an_outcome,
)
