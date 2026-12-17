from typing import Protocol

from factory_cli.domain.ticket import Ticket


class Tracker(Protocol):
    def save(self, change_id: str, ticket: Ticket) -> None: ...

    def load_all(self, change_id: str) -> tuple[Ticket, ...]: ...
