from collections.abc import Callable
from dataclasses import dataclass

from factory_cli.config.models import Limits


@dataclass(frozen=True)
class LimitHit:
    limit: str
    configured: object
    observed: object


@dataclass(frozen=True)
class RunProgress:
    run_minutes: float
    ticket_minutes: dict[str, float]
    cost_usd: float


type LimitRule = Callable[[Limits, RunProgress], LimitHit | None]


def run_minutes_limit(limits: Limits, progress: RunProgress) -> LimitHit | None:
    if progress.run_minutes <= limits.max_minutes_per_run:
        return None
    return LimitHit(
        "max_minutes_per_run", limits.max_minutes_per_run, round(progress.run_minutes, 1)
    )


def ticket_minutes_limit(limits: Limits, progress: RunProgress) -> LimitHit | None:
    for ticket_id, minutes in progress.ticket_minutes.items():
        if minutes > limits.max_minutes_per_ticket:
            return LimitHit(
                "max_minutes_per_ticket",
                limits.max_minutes_per_ticket,
                f"{ticket_id}: {minutes:.1f}",
            )
    return None


def budget_limit(limits: Limits, progress: RunProgress) -> LimitHit | None:
    if limits.max_budget_usd is None or progress.cost_usd <= limits.max_budget_usd:
        return None
    return LimitHit("max_budget_usd", limits.max_budget_usd, round(progress.cost_usd, 2))


LIMIT_RULES: tuple[LimitRule, ...] = (run_minutes_limit, ticket_minutes_limit, budget_limit)


def first_limit_hit(limits: Limits, progress: RunProgress) -> LimitHit | None:
    for rule in LIMIT_RULES:
        hit = rule(limits, progress)
        if hit is not None:
            return hit
    return None
