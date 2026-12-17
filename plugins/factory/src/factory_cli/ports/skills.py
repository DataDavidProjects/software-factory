from typing import Protocol


class SkillCatalog(Protocol):
    def installed(self) -> frozenset[str]: ...
