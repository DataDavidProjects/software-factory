from typing import Protocol

from factory_cli.domain.evals import CheckResult, EvalCase, SubjectOutput
from factory_cli.ports.judge import JudgePort


class CheckRunner(Protocol):
    def run(
        self, case: EvalCase, output: SubjectOutput, default_budget: int
    ) -> tuple[CheckResult, ...]: ...


class JudgedScorer(Protocol):
    def score(
        self, case: EvalCase, output: SubjectOutput, judge: JudgePort
    ) -> tuple[CheckResult, ...]: ...
