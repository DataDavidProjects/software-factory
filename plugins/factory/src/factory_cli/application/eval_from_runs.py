from factory_cli.domain.eval_runs import (
    TicketFacts,
    TicketFlip,
    TierMetrics,
    flips_between,
    has_enough,
    metrics_by_tier,
)
from factory_cli.ports.run_history import RunHistory

TOKEN_NOTE = "tokens are those of the last dispatch of each ticket"


def collect(history: RunHistory, change_ids: tuple[str, ...]) -> tuple[TicketFacts, ...]:
    names = change_ids or history.change_ids()
    return tuple(fact for name in names for fact in history.tickets(name))


def percent(value: float) -> str:
    return f"{value * 100:.0f}%"


def tokens_text(metrics: TierMetrics) -> str:
    per_ticket = metrics.tokens_per_ticket
    return "null" if per_ticket is None else f"{per_ticket:.0f} ({metrics.tokens_known} known)"


def tier_line(metrics: TierMetrics, minimum: int) -> str:
    head = f"{metrics.tier}: {metrics.tickets} tickets"
    if not has_enough(metrics, minimum):
        return f"{head}, not enough data (minimum {minimum}); no ranking"
    return (
        f"{head}, first-pass {percent(metrics.first_pass_rate)} "
        f"({metrics.first_pass}/{metrics.tickets}), "
        f"retries {metrics.retries_per_ticket:.2f}/ticket, "
        f"escalated {percent(metrics.escalation_rate)}, "
        f"approved {percent(metrics.approval_rate)}, tokens/ticket {tokens_text(metrics)}"
    )


def describe_metrics(facts: tuple[TicketFacts, ...], minimum: int) -> str:
    if not facts:
        return "no tickets found in the run records"
    lines = [tier_line(metrics, minimum) for metrics in metrics_by_tier(facts)]
    return "\n".join([*lines, TOKEN_NOTE])


def flip_line(flip: TicketFlip) -> str:
    kind = "pass to fail" if flip.is_regression else "fail to pass"
    return f"  {flip.ticket_id}: {kind}"


def describe_flips(before: tuple[TicketFacts, ...], after: tuple[TicketFacts, ...]) -> str:
    flips = flips_between(before, after)
    if not flips:
        return "no ticket changed its first-pass result"
    return "\n".join(
        ["tickets that changed first-pass result (regressions first):", *map(flip_line, flips)]
    )
