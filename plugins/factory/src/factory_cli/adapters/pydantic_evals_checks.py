from dataclasses import dataclass

from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import EvaluationReason, Evaluator, EvaluatorContext

from factory_cli.application.eval_checks import run_checks
from factory_cli.domain.evals import CheckResult, EvalCase, EvalStatus, SubjectOutput


@dataclass
class CheckEvaluator(Evaluator[EvalCase, SubjectOutput, None]):
    default_budget: int

    def evaluate(
        self, ctx: EvaluatorContext[EvalCase, SubjectOutput, None]
    ) -> dict[str, EvaluationReason]:
        results = run_checks(ctx.inputs, ctx.output, self.default_budget)
        return {r.name: EvaluationReason(r.status.value, r.detail or None) for r in results}


class PydanticEvalsChecks:
    def run(
        self, case: EvalCase, output: SubjectOutput, default_budget: int
    ) -> tuple[CheckResult, ...]:
        if not case.checks:
            return ()
        dataset = Dataset(
            name=case.id,
            cases=[Case(name=case.id, inputs=case)],
            evaluators=[CheckEvaluator(default_budget)],
        )
        report = dataset.evaluate_sync(lambda _: output, progress=False)
        labels = report.cases[0].labels
        return tuple(
            CheckResult(name, EvalStatus(label.value), label.reason or "")
            for name, label in labels.items()
        )
