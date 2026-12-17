import json

from factory_cli.application.gate import stray_files
from factory_cli.application.ticket_file import TicketParseError, parse_ticket
from factory_cli.domain.evals import CheckResult, EvalCase, EvalStatus, SubjectOutput
from factory_cli.domain.ticket_rules import TicketLimitsView, check_ticket_set


def passed(name: str) -> CheckResult:
    return CheckResult(name, EvalStatus.PASSED)


def failed(name: str, detail: str) -> CheckResult:
    return CheckResult(name, EvalStatus.FAILED, detail)


def errored(name: str, detail: str) -> CheckResult:
    return CheckResult(name, EvalStatus.ERRORED, detail)


def check_gate(case: EvalCase, output: SubjectOutput, _budget: int) -> CheckResult:
    if output.gate_passed is None:
        return errored("gate", "no gate result was produced")
    return passed("gate") if output.gate_passed else failed("gate", "the gate commands failed")


def check_scope(case: EvalCase, output: SubjectOutput, _budget: int) -> CheckResult:
    stray = stray_files(output.changed_files, case.owned_files)
    return (
        failed("scope", f"changed outside scope: {', '.join(stray)}") if stray else passed("scope")
    )


TICKET_SEPARATOR = "\n===\n"


def split_ticket_documents(text: str) -> list[str]:
    parts = [part.strip() + "\n" for part in text.split(TICKET_SEPARATOR) if part.strip()]
    return parts or [text]


def check_ticket_schema(case: EvalCase, output: SubjectOutput, _budget: int) -> CheckResult:
    try:
        tickets = tuple(parse_ticket(part) for part in split_ticket_documents(output.text))
    except TicketParseError as error:
        return failed("ticket_schema", str(error))
    messages = check_ticket_set(tickets, TicketLimitsView(max_criteria=5, max_files=8))
    return failed("ticket_schema", "; ".join(messages)) if messages else passed("ticket_schema")


def parse_findings(text: str) -> object:
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start : end + 1]) if start >= 0 and end > start else None


def finding_problem(item: object) -> str | None:
    if not isinstance(item, dict):
        return "a finding is not an object"
    missing = [key for key in ("file", "claim") if not str(item.get(key, "")).strip()]
    return f"a finding lacks {missing}" if missing else None


def findings_problem(data: object) -> str | None:
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        return "reply has no findings list"
    found = [finding_problem(item) for item in data["findings"]]
    return next((message for message in found if message), None)


def check_finding_schema(case: EvalCase, output: SubjectOutput, _budget: int) -> CheckResult:
    try:
        data = parse_findings(output.text)
    except ValueError:
        return failed("finding_schema", "reply is not valid JSON")
    message = findings_problem(data)
    return failed("finding_schema", message) if message else passed("finding_schema")


def check_token_budget(case: EvalCase, output: SubjectOutput, default_budget: int) -> CheckResult:
    budget = case.token_budget or default_budget
    if output.tokens is None:
        return errored("token_budget", "the runner did not report tokens")
    if output.tokens > budget:
        return failed("token_budget", f"used {output.tokens} tokens, budget {budget}")
    return passed("token_budget")


CHECKS = {
    "gate": check_gate,
    "scope": check_scope,
    "ticket_schema": check_ticket_schema,
    "finding_schema": check_finding_schema,
    "token_budget": check_token_budget,
}


def run_checks(
    case: EvalCase, output: SubjectOutput, default_budget: int
) -> tuple[CheckResult, ...]:
    return tuple(CHECKS[name](case, output, default_budget) for name in case.checks)
