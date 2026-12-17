from dataclasses import dataclass
from enum import Enum

from factory_cli.domain.errors import DomainError
from factory_cli.domain.rules import Rule, require_valid

EVAL_STAGES = ("tickets", "review", "build")
CHECK_NAMES = ("ticket_schema", "finding_schema", "scope", "gate", "token_budget")
JUDGED_NAMES = ("ticket_quality", "review_recall")


class EvalStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    ERRORED = "errored"
    SKIPPED = "skipped"
    FLAKY = "flaky"


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: EvalStatus
    detail: str = ""
    advisory: bool = False


@dataclass(frozen=True)
class EvalCase:
    id: str
    stage: str
    input: str
    checks: tuple[str, ...] = ()
    judged: tuple[str, ...] = ()
    seeded_defects: tuple[str, ...] = ()
    owned_files: tuple[str, ...] = ()
    token_budget: int | None = None
    fixture: str | None = None

    def __post_init__(self) -> None:
        require_valid(CASE_RULES, self)


def stage_is_known(case: EvalCase) -> str | None:
    return None if case.stage in EVAL_STAGES else f"unknown stage {case.stage!r}"


def checks_are_known(case: EvalCase) -> str | None:
    unknown = [name for name in case.checks if name not in CHECK_NAMES]
    return f"unknown checks {unknown}" if unknown else None


def judged_are_known(case: EvalCase) -> str | None:
    unknown = [name for name in case.judged if name not in JUDGED_NAMES]
    return f"unknown judged metrics {unknown}" if unknown else None


def recall_needs_defects(case: EvalCase) -> str | None:
    needs = "review_recall" in case.judged and not case.seeded_defects
    return "review_recall needs at least one seeded defect" if needs else None


def case_has_id(case: EvalCase) -> str | None:
    return None if case.id else "case has no id"


CASE_RULES: tuple[Rule[EvalCase], ...] = (
    case_has_id,
    stage_is_known,
    checks_are_known,
    judged_are_known,
    recall_needs_defects,
)


@dataclass(frozen=True)
class SubjectOutput:
    text: str
    tokens: int | None
    changed_files: tuple[str, ...] = ()
    gate_passed: bool | None = None


@dataclass(frozen=True)
class CaseOutcome:
    case_id: str
    status: EvalStatus
    checks: tuple[CheckResult, ...]
    tokens: int | None
    model: str
    effort: str


def status_of(checks: tuple[CheckResult, ...]) -> EvalStatus:
    deciding = [check for check in checks if not check.advisory]
    statuses = {check.status for check in deciding}
    if EvalStatus.FAILED in statuses:
        return EvalStatus.FAILED
    if EvalStatus.ERRORED in statuses:
        return EvalStatus.ERRORED
    return EvalStatus.PASSED


class EvalConfigError(DomainError):
    pass


def combine_trials(outcomes: tuple[CaseOutcome, ...]) -> CaseOutcome:
    first = outcomes[0]
    statuses = {outcome.status for outcome in outcomes}
    known = [o.tokens for o in outcomes if o.tokens is not None]
    tokens = sum(known) if known else None
    status = first.status if len(statuses) == 1 else EvalStatus.FLAKY
    return CaseOutcome(first.case_id, status, first.checks, tokens, first.model, first.effort)
