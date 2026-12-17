from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SpecResult:
    valid: bool
    message: str


class SpecTool(Protocol):
    def validate(self, change_id: str) -> SpecResult: ...
