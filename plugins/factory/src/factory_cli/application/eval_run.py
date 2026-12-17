from dataclasses import dataclass

from factory_cli.application.budgeted_judge import BudgetedJudge
from factory_cli.application.eval_settings import ResolvedEvals
from factory_cli.domain.eval_report import EvalReport
from factory_cli.domain.evals import (
    CaseOutcome,
    CheckResult,
    EvalCase,
    EvalStatus,
    SubjectOutput,
    combine_trials,
    status_of,
)
from factory_cli.ports.eval_checks import CheckRunner, JudgedScorer
from factory_cli.ports.eval_subject import SubjectError, SubjectPort


@dataclass(frozen=True)
class EvalDeps:
    subject: SubjectPort
    checks: CheckRunner
    judged: JudgedScorer
    judge: BudgetedJudge
    judged_enabled: bool = False
    trials: int = 1


@dataclass
class RunTally:
    subject_tokens: int = 0

    def add(self, tokens: int | None) -> None:
        self.subject_tokens += tokens or 0


def cap_reason(tally: RunTally, judge: BudgetedJudge, settings: ResolvedEvals) -> str:
    spent = tally.subject_tokens + judge.tokens_used
    if judge.exhausted or judge.calls >= settings.max_judge_calls:
        return f"judge call cap of {settings.max_judge_calls} reached"
    if spent >= settings.max_tokens:
        return f"token cap of {settings.max_tokens} reached ({spent} used)"
    return ""


def subject_failure(case: EvalCase, settings: ResolvedEvals, error: SubjectError) -> CaseOutcome:
    check = CheckResult("subject", EvalStatus.ERRORED, str(error))
    return CaseOutcome(
        case.id, EvalStatus.ERRORED, (check,), None, settings.subject.model, settings.subject.effort
    )


def needs_judge(case: EvalCase) -> bool:
    return bool(case.judged)


def judged_results(
    deps: EvalDeps, case: EvalCase, output: SubjectOutput
) -> tuple[CheckResult, ...]:
    wanted = deps.judged_enabled and needs_judge(case)
    return deps.judged.score(case, output, deps.judge) if wanted else ()


def evaluate_trials(deps: EvalDeps, case: EvalCase, settings: ResolvedEvals) -> CaseOutcome | None:
    outcomes: list[CaseOutcome] = []
    for _ in range(deps.trials):
        outcome = evaluate_case(deps, case, settings)
        if outcome is None:
            return None
        outcomes.append(outcome)
    return combine_trials(tuple(outcomes))


def evaluate_case(deps: EvalDeps, case: EvalCase, settings: ResolvedEvals) -> CaseOutcome | None:
    try:
        output = deps.subject.run(case, settings.subject.model, settings.subject.effort)
    except SubjectError as error:
        return subject_failure(case, settings, error)
    fixed = deps.checks.run(case, output, settings.token_budget_per_case)
    judged = judged_results(deps, case, output)
    if deps.judge.exhausted:
        return None
    checks = (*fixed, *judged)
    return CaseOutcome(
        case.id,
        status_of(checks),
        checks,
        output.tokens,
        settings.subject.model,
        settings.subject.effort,
    )


def finish(
    dataset: str,
    settings: ResolvedEvals,
    outcomes: list[CaseOutcome],
    skipped: list[str],
    reason: str,
    deps: EvalDeps,
) -> EvalReport:
    return EvalReport(
        dataset,
        settings.subject.model,
        settings.subject.effort,
        settings.judge.model,
        tuple(outcomes),
        tuple(skipped),
        reason,
        deps.judge.calls,
    )


def run_eval(
    deps: EvalDeps, cases: tuple[EvalCase, ...], settings: ResolvedEvals, dataset: str
) -> EvalReport:
    tally = RunTally()
    outcomes: list[CaseOutcome] = []
    reason = ""
    for position, case in enumerate(cases):
        reason = cap_reason(tally, deps.judge, settings)
        if reason:
            return finish(dataset, settings, outcomes, skipped_ids(cases[position:]), reason, deps)
        outcome = evaluate_trials(deps, case, settings)
        if outcome is None:
            reason = cap_reason(tally, deps.judge, settings)
            return finish(dataset, settings, outcomes, skipped_ids(cases[position:]), reason, deps)
        tally.add(outcome.tokens)
        outcomes.append(outcome)
    return finish(dataset, settings, outcomes, [], "", deps)


def skipped_ids(cases: tuple[EvalCase, ...]) -> list[str]:
    return [case.id for case in cases]
