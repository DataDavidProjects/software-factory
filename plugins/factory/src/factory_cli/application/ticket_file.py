import re

import yaml

from factory_cli.domain.errors import DomainError
from factory_cli.domain.ticket import Ticket

FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
CRITERIA_HEADING = "## Acceptance criteria"


class TicketParseError(Exception):
    pass


def split_front_matter(text: str) -> tuple[dict[str, object], str]:
    match = FRONT_MATTER.match(text)
    if match is None:
        raise TicketParseError("ticket needs front matter between --- lines")
    try:
        data = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as error:
        raise TicketParseError(f"front matter is not valid YAML: {error}") from error
    return dict(data), match.group(2)


def criteria_from(body: str) -> tuple[str, ...]:
    if CRITERIA_HEADING not in body:
        return ()
    section = body.split(CRITERIA_HEADING, 1)[1].split("\n## ", 1)[0]
    items = (line[2:].strip() for line in section.splitlines() if line.startswith("- "))
    return tuple(item for item in items if item)


def text_list(value: object) -> tuple[str, ...]:
    return tuple(str(item) for item in value) if isinstance(value, list) else ()


def parse_ticket(text: str) -> Ticket:
    data, body = split_front_matter(text)
    try:
        return Ticket(
            id=str(data.get("id", "")),
            title=str(data.get("title", "")),
            criteria=criteria_from(body),
            owned_files=text_list(data.get("owned_files")),
            depends_on=text_list(data.get("depends_on")),
            spec_ref=str(data.get("spec", "")),
            tests=text_list(data.get("tests")),
            model_override=str(data["model"]) if data.get("model") else None,
        )
    except DomainError as error:
        raise TicketParseError(str(error)) from error


def render_ticket(ticket: Ticket) -> str:
    front = {
        "id": ticket.id,
        "title": ticket.title,
        "spec": ticket.spec_ref,
        "depends_on": list(ticket.depends_on),
        "owned_files": list(ticket.owned_files),
        "tests": list(ticket.tests),
        "model": ticket.model_override or "",
    }
    header = yaml.safe_dump(front, sort_keys=False).strip()
    criteria = "\n".join(f"- {item}" for item in ticket.criteria)
    return f"---\n{header}\n---\n\n{CRITERIA_HEADING}\n\n{criteria}\n"
