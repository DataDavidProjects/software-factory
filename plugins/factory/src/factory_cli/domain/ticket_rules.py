from collections.abc import Callable
from dataclasses import dataclass

from factory_cli.domain.ticket import Ticket


@dataclass(frozen=True)
class TicketLimitsView:
    max_criteria: int
    max_files: int


type SetRule = Callable[[tuple[Ticket, ...], TicketLimitsView], list[str]]


def has_criteria(tickets: tuple[Ticket, ...], _limits: TicketLimitsView) -> list[str]:
    return [f"{t.id} has no acceptance criteria" for t in tickets if not t.criteria]


def owns_files(tickets: tuple[Ticket, ...], _limits: TicketLimitsView) -> list[str]:
    return [f"{t.id} owns no files" for t in tickets if not t.owned_files]


def within_size(tickets: tuple[Ticket, ...], limits: TicketLimitsView) -> list[str]:
    too_many = [t for t in tickets if len(t.criteria) > limits.max_criteria]
    return [
        f"{t.id} has {len(t.criteria)} acceptance criteria (limit {limits.max_criteria}): "
        "split it, for example one ticket per criterion group"
        for t in too_many
    ]


def within_file_limit(tickets: tuple[Ticket, ...], limits: TicketLimitsView) -> list[str]:
    too_many = [t for t in tickets if len(t.owned_files) > limits.max_files]
    return [
        f"{t.id} owns {len(t.owned_files)} files (limit {limits.max_files}): split it"
        for t in too_many
    ]


def known_dependencies(tickets: tuple[Ticket, ...], _limits: TicketLimitsView) -> list[str]:
    known = {t.id for t in tickets}
    return [
        f"{t.id} depends on unknown ticket {dep}"
        for t in tickets
        for dep in t.depends_on
        if dep not in known
    ]


def find_cycle(tickets: tuple[Ticket, ...]) -> list[str] | None:
    graph = {t.id: [d for d in t.depends_on if d in {x.id for x in tickets}] for t in tickets}
    for start in graph:
        path = walk(graph, start, [])
        if path:
            return path
    return None


def walk(graph: dict[str, list[str]], node: str, trail: list[str]) -> list[str] | None:
    if node in trail:
        return [*trail[trail.index(node) :], node]
    for neighbour in graph[node]:
        found = walk(graph, neighbour, [*trail, node])
        if found:
            return found
    return None


def acyclic(tickets: tuple[Ticket, ...], _limits: TicketLimitsView) -> list[str]:
    cycle = find_cycle(tickets)
    return [f"dependency cycle: {' -> '.join(cycle)}"] if cycle else []


def ancestors(tickets: tuple[Ticket, ...], ticket_id: str) -> set[str]:
    by_id = {t.id: t for t in tickets}
    seen: set[str] = set()
    pending = list(by_id[ticket_id].depends_on)
    while pending:
        current = pending.pop()
        if current in seen or current not in by_id:
            continue
        seen.add(current)
        pending.extend(by_id[current].depends_on)
    return seen


def can_run_together(tickets: tuple[Ticket, ...], first: Ticket, second: Ticket) -> bool:
    first_depends = second.id in ancestors(tickets, first.id)
    second_depends = first.id in ancestors(tickets, second.id)
    return not first_depends and not second_depends


def normalized(path: str) -> str:
    return path.strip("/")


def paths_overlap(left: str, right: str) -> bool:
    a, b = normalized(left), normalized(right)
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def shared_path(first: Ticket, second: Ticket) -> str | None:
    for mine in first.owned_files:
        for theirs in second.owned_files:
            if paths_overlap(mine, theirs):
                return mine if len(normalized(mine)) <= len(normalized(theirs)) else theirs
    return None


def pairs(tickets: tuple[Ticket, ...]) -> list[tuple[Ticket, Ticket]]:
    return [(a, b) for index, a in enumerate(tickets) for b in tickets[index + 1 :]]


def no_overlap_between_parallel(
    tickets: tuple[Ticket, ...], _limits: TicketLimitsView
) -> list[str]:
    messages: list[str] = []
    for first, second in pairs(tickets):
        path = shared_path(first, second)
        if path and can_run_together(tickets, first, second):
            messages.append(f"{first.id} and {second.id} can run together but both own {path}")
    return messages


SET_RULES: tuple[SetRule, ...] = (
    has_criteria,
    owns_files,
    within_size,
    within_file_limit,
    known_dependencies,
    acyclic,
    no_overlap_between_parallel,
)


def check_ticket_set(tickets: tuple[Ticket, ...], limits: TicketLimitsView) -> list[str]:
    return [message for rule in SET_RULES for message in rule(tickets, limits)]
