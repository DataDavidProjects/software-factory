from dataclasses import dataclass

from factory_cli.domain.rules import Rule, require_valid

PASS = "pass"
FAIL_PREFIX = "fail: "


@dataclass(frozen=True)
class Verdict:
    passed: bool
    reason: str = ""

    def __post_init__(self) -> None:
        require_valid(VERDICT_RULES, self)

    def to_line(self) -> str:
        return PASS if self.passed else f"{FAIL_PREFIX}{self.reason}"


def failure_names_a_reason(verdict: Verdict) -> str | None:
    return "a failing verdict needs a reason" if not verdict.passed and not verdict.reason else None


def pass_has_no_reason(verdict: Verdict) -> str | None:
    return "a passing verdict carries no reason" if verdict.passed and verdict.reason else None


VERDICT_RULES: tuple[Rule[Verdict], ...] = (failure_names_a_reason, pass_has_no_reason)


def verdict_from_line(line: str) -> Verdict:
    first = line.strip()
    if first == PASS:
        return Verdict(True)
    if first.startswith(FAIL_PREFIX):
        return Verdict(False, first.removeprefix(FAIL_PREFIX).strip())
    return Verdict(False, "check file does not start with pass or fail")
