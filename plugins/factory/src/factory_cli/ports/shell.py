from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ShellResult:
    exit_code: int
    output: str


class Shell(Protocol):
    def run(self, command: str, cwd: str, timeout_seconds: int) -> ShellResult: ...
