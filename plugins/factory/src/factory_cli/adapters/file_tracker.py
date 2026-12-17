from pathlib import Path

from factory_cli.application.ticket_file import parse_ticket, render_ticket
from factory_cli.domain.stage import Stage, folder_name
from factory_cli.domain.ticket import Ticket


class FileTracker:
    def __init__(self, project_root: Path) -> None:
        self.base = project_root / ".factory"

    def folder(self, change_id: str) -> Path:
        return self.base / change_id / folder_name(Stage.TICKETS)

    def save(self, change_id: str, ticket: Ticket) -> None:
        target = self.folder(change_id) / f"{ticket.id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_ticket(ticket), encoding="utf-8")

    def load_all(self, change_id: str) -> tuple[Ticket, ...]:
        files = sorted(self.folder(change_id).glob("T-*.md"))
        return tuple(parse_ticket(file.read_text(encoding="utf-8")) for file in files)
