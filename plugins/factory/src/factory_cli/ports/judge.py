from typing import Protocol

from pydantic import BaseModel


class JudgeError(Exception):
    pass


class JudgeUnavailable(JudgeError):
    pass


class JudgeUnparseable(JudgeError):
    pass


class JudgeBudgetReached(JudgeError):
    pass


class JudgePort(Protocol):
    @property
    def model(self) -> str: ...

    @property
    def tokens_used(self) -> int: ...

    def complete[T: BaseModel](self, prompt: str, schema: type[T]) -> T: ...

    def complete_text(self, prompt: str) -> str: ...
