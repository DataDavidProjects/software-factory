import re
from dataclasses import dataclass

from factory_cli.domain.rules import Rule, require_valid

TICKET_ID = re.compile(r"^T-\d{3,}$")


@dataclass(frozen=True)
class Ticket:
    id: str
    title: str
    criteria: tuple[str, ...]
    owned_files: tuple[str, ...]
    depends_on: tuple[str, ...] = ()
    spec_ref: str = ""
    tests: tuple[str, ...] = ()
    model_override: str | None = None

    def __post_init__(self) -> None:
        require_valid(TICKET_SHAPE_RULES, self)


def id_is_well_formed(ticket: Ticket) -> str | None:
    return None if TICKET_ID.match(ticket.id) else f"ticket id {ticket.id!r} must look like T-001"


def title_is_present(ticket: Ticket) -> str | None:
    return None if ticket.title.strip() else f"{ticket.id} has no title"


def does_not_depend_on_itself(ticket: Ticket) -> str | None:
    return f"{ticket.id} depends on itself" if ticket.id in ticket.depends_on else None


TICKET_SHAPE_RULES: tuple[Rule[Ticket], ...] = (
    id_is_well_formed,
    title_is_present,
    does_not_depend_on_itself,
)
