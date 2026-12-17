from pydantic import BaseModel

from factory_cli.ports.judge import JudgeBudgetReached, JudgePort


class BudgetedJudge:
    def __init__(self, inner: JudgePort, max_calls: int) -> None:
        self.inner = inner
        self.max_calls = max_calls
        self.calls = 0
        self.exhausted = False

    @property
    def model(self) -> str:
        return self.inner.model

    @property
    def tokens_used(self) -> int:
        return self.inner.tokens_used

    def spend(self) -> None:
        if self.calls >= self.max_calls:
            self.exhausted = True
            raise JudgeBudgetReached(f"judge call cap of {self.max_calls} reached")
        self.calls += 1

    def complete[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        self.spend()
        return self.inner.complete(prompt, schema)

    def complete_text(self, prompt: str) -> str:
        self.spend()
        return self.inner.complete_text(prompt)
