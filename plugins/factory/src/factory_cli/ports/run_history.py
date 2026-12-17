from typing import Protocol

from factory_cli.domain.eval_runs import TicketFacts


class RunHistory(Protocol):
    def change_ids(self) -> tuple[str, ...]: ...

    def tickets(self, change_id: str) -> tuple[TicketFacts, ...]: ...
