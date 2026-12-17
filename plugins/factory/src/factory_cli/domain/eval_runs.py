from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class TicketFacts:
    change_id: str
    ticket_id: str
    tier: str
    first_pass: bool
    retries: int
    escalated: bool
    approved: bool
    tokens: int | None


@dataclass(frozen=True)
class TierMetrics:
    tier: str
    tickets: int
    first_pass: int
    retries: int
    escalated: int
    approved: int
    tokens: int | None
    tokens_known: int

    @property
    def first_pass_rate(self) -> float:
        return self.first_pass / self.tickets

    @property
    def retries_per_ticket(self) -> float:
        return self.retries / self.tickets

    @property
    def escalation_rate(self) -> float:
        return self.escalated / self.tickets

    @property
    def approval_rate(self) -> float:
        return self.approved / self.tickets

    @property
    def tokens_per_ticket(self) -> float | None:
        return (
            None
            if not self.tokens_known or self.tokens is None
            else self.tokens / self.tokens_known
        )


def known_tokens(facts: list[TicketFacts]) -> list[int]:
    return [fact.tokens for fact in facts if fact.tokens is not None]


def metrics_for(tier: str, facts: list[TicketFacts]) -> TierMetrics:
    tokens = known_tokens(facts)
    return TierMetrics(
        tier,
        len(facts),
        sum(1 for fact in facts if fact.first_pass),
        sum(fact.retries for fact in facts),
        sum(1 for fact in facts if fact.escalated),
        sum(1 for fact in facts if fact.approved),
        sum(tokens) if tokens else None,
        len(tokens),
    )


def metrics_by_tier(facts: tuple[TicketFacts, ...]) -> tuple[TierMetrics, ...]:
    groups: dict[str, list[TicketFacts]] = defaultdict(list)
    for fact in facts:
        groups[fact.tier].append(fact)
    return tuple(metrics_for(tier, groups[tier]) for tier in sorted(groups))


def has_enough(metrics: TierMetrics, minimum: int) -> bool:
    return metrics.tickets >= minimum


@dataclass(frozen=True)
class TicketFlip:
    ticket_id: str
    before: bool
    after: bool

    @property
    def is_regression(self) -> bool:
        return self.before and not self.after


def first_pass_by_ticket(facts: tuple[TicketFacts, ...]) -> dict[str, bool]:
    return {fact.ticket_id: fact.first_pass for fact in facts}


def flips_between(
    before: tuple[TicketFacts, ...], after: tuple[TicketFacts, ...]
) -> tuple[TicketFlip, ...]:
    left, right = first_pass_by_ticket(before), first_pass_by_ticket(after)
    shared = sorted(set(left) & set(right))
    changed = [
        TicketFlip(name, left[name], right[name]) for name in shared if left[name] != right[name]
    ]
    return tuple(sorted(changed, key=lambda flip: (not flip.is_regression, flip.ticket_id)))
