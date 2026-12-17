from typing import Protocol

from factory_cli.domain.evals import EvalCase, SubjectOutput


class SubjectError(Exception):
    pass


class SubjectPort(Protocol):
    def run(self, case: EvalCase, model: str, effort: str) -> SubjectOutput: ...
