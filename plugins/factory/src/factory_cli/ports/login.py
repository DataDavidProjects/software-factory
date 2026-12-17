from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LoginStatus:
    logged_in: bool
    method: str
    detail: str


class LoginProbe(Protocol):
    def status(self) -> LoginStatus: ...
