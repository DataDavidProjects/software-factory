from dataclasses import dataclass

from factory_cli.domain.evals import CaseOutcome, EvalStatus


@dataclass(frozen=True)
class EvalReport:
    dataset: str
    subject_model: str
    subject_effort: str
    judge_model: str
    outcomes: tuple[CaseOutcome, ...]
    skipped: tuple[str, ...] = ()
    stopped_reason: str = ""
    judge_calls: int = 0

    def count(self, status: EvalStatus) -> int:
        return sum(1 for outcome in self.outcomes if outcome.status is status)

    @property
    def finished(self) -> int:
        return len(self.outcomes)

    @property
    def pass_rate(self) -> float | None:
        counted = self.count(EvalStatus.PASSED) + self.count(EvalStatus.FAILED)
        return self.count(EvalStatus.PASSED) / counted if counted else None

    @property
    def tokens(self) -> int | None:
        known = [o.tokens for o in self.outcomes if o.tokens is not None]
        return sum(known) if known else None


@dataclass(frozen=True)
class CaseDifference:
    case_id: str
    left: EvalStatus | None
    right: EvalStatus | None


@dataclass(frozen=True)
class Comparison:
    left: EvalReport
    right: EvalReport
    differences: tuple[CaseDifference, ...]

    @property
    def regressions(self) -> tuple[CaseDifference, ...]:
        return tuple(
            d for d in self.differences if is_flip(d, EvalStatus.PASSED, EvalStatus.FAILED)
        )

    @property
    def fixes(self) -> tuple[CaseDifference, ...]:
        return tuple(
            d for d in self.differences if is_flip(d, EvalStatus.FAILED, EvalStatus.PASSED)
        )


def is_flip(difference: CaseDifference, before: EvalStatus, after: EvalStatus) -> bool:
    return difference.left is before and difference.right is after


def status_by_case(report: EvalReport) -> dict[str, EvalStatus]:
    return {outcome.case_id: outcome.status for outcome in report.outcomes}


def compare_reports(left: EvalReport, right: EvalReport) -> Comparison:
    left_map, right_map = status_by_case(left), status_by_case(right)
    names = sorted(set(left_map) | set(right_map))
    differing = [name for name in names if left_map.get(name) != right_map.get(name)]
    differences = tuple(
        CaseDifference(name, left_map.get(name), right_map.get(name)) for name in differing
    )
    return Comparison(left, right, differences)
