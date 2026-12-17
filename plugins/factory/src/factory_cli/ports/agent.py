from typing import Protocol


class Agent(Protocol):
    @property
    def name(self) -> str: ...

    def resolve_model(self, alias: str) -> str: ...

    def known_aliases(self) -> tuple[str, ...]: ...
