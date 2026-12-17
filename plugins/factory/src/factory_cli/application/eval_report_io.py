import json
from pathlib import Path
from typing import Any

from factory_cli.domain.eval_report import CaseDifference, Comparison, EvalReport
from factory_cli.domain.evals import CaseOutcome, CheckResult, EvalStatus

REPORT_VERSION = 1


class ReportError(Exception):
    pass


def check_to_data(check: CheckResult) -> dict[str, Any]:
    return {
        "name": check.name,
        "status": check.status.value,
        "detail": check.detail,
        "advisory": check.advisory,
    }


def outcome_to_data(outcome: CaseOutcome) -> dict[str, Any]:
    return {
        "case": outcome.case_id,
        "status": outcome.status.value,
        "tokens": outcome.tokens,
        "model": outcome.model,
        "effort": outcome.effort,
        "checks": [check_to_data(check) for check in outcome.checks],
    }


def report_to_data(report: EvalReport) -> dict[str, Any]:
    return {
        "v": REPORT_VERSION,
        "dataset": report.dataset,
        "subject": {"model": report.subject_model, "effort": report.subject_effort},
        "judge": {"model": report.judge_model},
        "judge_calls": report.judge_calls,
        "pass_rate": report.pass_rate,
        "errored": report.count(EvalStatus.ERRORED),
        "tokens": report.tokens,
        "finished": [outcome_to_data(outcome) for outcome in report.outcomes],
        "skipped": list(report.skipped),
        "stopped_reason": report.stopped_reason,
    }


def check_from_data(data: dict[str, Any]) -> CheckResult:
    return CheckResult(
        data["name"],
        EvalStatus(data["status"]),
        data.get("detail", ""),
        data.get("advisory", False),
    )


def outcome_from_data(data: dict[str, Any]) -> CaseOutcome:
    checks = tuple(check_from_data(item) for item in data["checks"])
    return CaseOutcome(
        data["case"],
        EvalStatus(data["status"]),
        checks,
        data["tokens"],
        data["model"],
        data["effort"],
    )


def report_from_data(data: dict[str, Any]) -> EvalReport:
    return EvalReport(
        data["dataset"],
        data["subject"]["model"],
        data["subject"]["effort"],
        data["judge"]["model"],
        tuple(outcome_from_data(item) for item in data["finished"]),
        tuple(data["skipped"]),
        data["stopped_reason"],
        data["judge_calls"],
    )


def write_report(report: EvalReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report_to_data(report), indent=2) + "\n", encoding="utf-8")


def read_report(path: Path) -> EvalReport:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return report_from_data(data)
    except (OSError, ValueError, KeyError) as error:
        raise ReportError(f"{path}: cannot read report ({error})") from error


def percent(rate: float | None) -> str:
    return "n/a" if rate is None else f"{rate * 100:.0f}%"


def tokens_text(tokens: int | None) -> str:
    return "null" if tokens is None else str(tokens)


def summary_line(report: EvalReport) -> str:
    return (
        f"{report.subject_model}/{report.subject_effort}: pass rate {percent(report.pass_rate)}, "
        f"passed {report.count(EvalStatus.PASSED)}, failed {report.count(EvalStatus.FAILED)}, "
        f"errored {report.count(EvalStatus.ERRORED)}, flaky {report.count(EvalStatus.FLAKY)}, skipped {len(report.skipped)}, "
        f"tokens {tokens_text(report.tokens)}"
    )


def difference_line(difference: CaseDifference) -> str:
    left = difference.left.value if difference.left else "absent"
    right = difference.right.value if difference.right else "absent"
    return f"  {difference.case_id}: {left} -> {right}"


def describe_comparison(comparison: Comparison) -> str:
    lines = [summary_line(comparison.left), summary_line(comparison.right)]
    if not comparison.differences:
        return "\n".join([*lines, "no case differs"])
    lines.append(
        f"flips: {len(comparison.regressions)} pass to fail, {len(comparison.fixes)} fail to pass"
    )
    lines.append("cases that differ:")
    lines.extend(difference_line(item) for item in comparison.differences)
    return "\n".join(lines)


def describe_report(report: EvalReport) -> str:
    lines = [summary_line(report)]
    if report.stopped_reason:
        lines.append(f"stopped: {report.stopped_reason}")
        lines.append(f"skipped cases: {', '.join(report.skipped) or 'none'}")
    return "\n".join(lines)
