from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class Liveness(str, Enum):
    LIVE = "live"
    EXITED = "exited"


@dataclass(frozen=True)
class WorkerSpec:
    ticket_id: str
    model: str
    effort: str
    prompt: str
    worktree: str
    log_path: str
    max_turns: int


@dataclass(frozen=True)
class WorkerHandle:
    worker_id: str
    ticket_id: str


@dataclass(frozen=True)
class WorkerReport:
    worker_id: str
    exit_code: int
    summary: str
    turns: int | None = None
    cost_usd: float | None = None
    rate_limited: bool = False

    @property
    def finished(self) -> bool:
        return self.exit_code == 0


class Runner(Protocol):
    def start(self, spec: WorkerSpec) -> WorkerHandle: ...

    def poll(self, handle: WorkerHandle) -> WorkerReport | None: ...

    def stop(self, handle: WorkerHandle) -> None: ...

    def liveness(self, handle: WorkerHandle) -> Liveness: ...

    def release(self, handle: WorkerHandle) -> None: ...
