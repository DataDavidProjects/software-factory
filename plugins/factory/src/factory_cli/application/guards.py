from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from factory_cli.config.models import Guards
from factory_cli.domain.ticket_state import TicketRun, TicketStatus


class GuardAction(str, Enum):
    ESCALATE_TICKET = "escalate_ticket"
    STOP_RUN = "stop_run"


@dataclass(frozen=True)
class GuardDecision:
    guard: str
    action: GuardAction
    reason: str


@dataclass(frozen=True)
class GuardContext:
    ticket: TicketRun
    settled: tuple[TicketStatus, ...]
    guards: Guards


type GuardRule = Callable[[GuardContext], GuardDecision | None]


def repeat_failure(context: GuardContext) -> GuardDecision | None:
    count = context.ticket.repeat_count
    limit = context.guards.repeat_failure_threshold
    if count < limit:
        return None
    reason = f"{context.ticket.ticket_id} failed the same way {count} times (limit {limit})"
    return GuardDecision("repeat_failure", GuardAction.ESCALATE_TICKET, reason)


def trailing_escalations(settled: tuple[TicketStatus, ...]) -> int:
    count = 0
    for status in reversed(settled):
        if status is not TicketStatus.ESCALATED:
            break
        count += 1
    return count


def circuit_breaker(context: GuardContext) -> GuardDecision | None:
    count = trailing_escalations(context.settled)
    limit = context.guards.circuit_breaker_escalations
    if count < limit:
        return None
    reason = f"{count} tickets in a row were escalated (limit {limit})"
    return GuardDecision("circuit_breaker", GuardAction.STOP_RUN, reason)


GUARD_RULES: tuple[GuardRule, ...] = (repeat_failure, circuit_breaker)


def evaluate_guards(context: GuardContext) -> list[GuardDecision]:
    decisions = (rule(context) for rule in GUARD_RULES)
    return [decision for decision in decisions if decision is not None]


def register_failure(ticket: TicketRun, new_hash: str) -> TicketRun:
    same = ticket.last_failure_hash == new_hash
    count = ticket.repeat_count + 1 if same else 1
    return ticket.with_changes(last_failure_hash=new_hash, repeat_count=count)
