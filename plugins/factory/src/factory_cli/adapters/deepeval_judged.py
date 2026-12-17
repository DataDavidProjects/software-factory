from typing import Any

from deepeval.metrics import GEval
from deepeval.models import DeepEvalBaseLLM
from deepeval.test_case import LLMTestCase, SingleTurnParams
from pydantic import BaseModel

from factory_cli.application.eval_prompts import Rubric
from factory_cli.domain.evals import CheckResult, EvalCase, EvalStatus, SubjectOutput
from factory_cli.ports.judge import JudgePort


class MissingJudge(Exception):
    pass


class PortJudge(DeepEvalBaseLLM):  # type: ignore[no-untyped-call]
    def __init__(self, judge: JudgePort) -> None:
        self.judge = judge
        super().__init__(model=judge.model)

    def load_model(self) -> "PortJudge":
        return self

    def generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: Any) -> Any:
        if schema is None:
            return self.judge.complete_text(prompt)
        return self.judge.complete(prompt, schema)

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None, **_: Any) -> Any:
        return self.generate(prompt, schema)

    def get_model_name(self) -> str:
        return str(self.judge.model)


def build_metric(judge: JudgePort | None, name: str, criteria: str, threshold: float) -> GEval:
    if judge is None:
        raise MissingJudge("a judged metric needs an explicit judge; no library default is used")
    return GEval(
        name=name,
        criteria=criteria,
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        model=PortJudge(judge),
        threshold=threshold,
        async_mode=False,
    )


def measure(metric: GEval, case: EvalCase, output: SubjectOutput) -> bool:
    test_case = LLMTestCase(input=case.input, actual_output=output.text)
    metric.measure(test_case, _show_indicator=False)
    return bool(metric.success)


def errored(name: str, error: Exception) -> CheckResult:
    return CheckResult(name, EvalStatus.ERRORED, f"{type(error).__name__}: {error}"[:300], True)


class DeepEvalScorer:
    def __init__(self, ticket_quality: Rubric, review_recall: Rubric) -> None:
        self.rubrics = {"ticket_quality": ticket_quality, "review_recall": review_recall}

    def score(
        self, case: EvalCase, output: SubjectOutput, judge: JudgePort
    ) -> tuple[CheckResult, ...]:
        results = [self.score_one(name, case, output, judge) for name in case.judged]
        return tuple(results)

    def score_one(
        self, name: str, case: EvalCase, output: SubjectOutput, judge: JudgePort
    ) -> CheckResult:
        try:
            if name == "review_recall":
                return self.recall(case, output, judge)
            return self.quality(case, output, judge)
        except Exception as error:  # noqa: BLE001 - a library error must not stop the run
            return errored(name, error)

    def quality(self, case: EvalCase, output: SubjectOutput, judge: JudgePort) -> CheckResult:
        rubric = self.rubrics["ticket_quality"]
        metric = build_metric(judge, rubric.name, rubric.criteria, rubric.threshold)
        good = measure(metric, case, output)
        status = EvalStatus.PASSED if good else EvalStatus.FAILED
        return CheckResult(rubric.name, status, f"score {metric.score}", True)

    def recall(self, case: EvalCase, output: SubjectOutput, judge: JudgePort) -> CheckResult:
        rubric = self.rubrics["review_recall"]
        named = [
            self.names_defect(rubric, defect, case, output, judge) for defect in case.seeded_defects
        ]
        found = sum(1 for item in named if item)
        total = len(case.seeded_defects)
        status = EvalStatus.PASSED if found == total else EvalStatus.FAILED
        return CheckResult(rubric.name, status, f"recall {found}/{total}", True)

    def names_defect(
        self, rubric: Rubric, defect: str, case: EvalCase, output: SubjectOutput, judge: JudgePort
    ) -> bool:
        metric = build_metric(judge, rubric.name, rubric.for_defect(defect), rubric.threshold)
        return measure(metric, case, output)
