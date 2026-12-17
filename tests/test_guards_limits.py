import re
from pathlib import Path

import pytest
from factory_cli.adapters.claude_cli_runner import ClaudeCliRunner, clean_env
from factory_cli.adapters.claude_login import parse_status
from factory_cli.application.gate import failure_hash, is_owned, stray_files
from factory_cli.application.guards import (
    GuardAction,
    GuardContext,
    evaluate_guards,
    register_failure,
    trailing_escalations,
)
from factory_cli.application.limits import RunProgress, first_limit_hit
from factory_cli.application.normalize import normalize_output, output_hash
from factory_cli.application.subscription_guard import SubscriptionError, ensure_subscription
from factory_cli.config.loader import load_config
from factory_cli.domain.gate import CommandResult, GateResult
from factory_cli.domain.ticket_state import TicketRun, TicketStatus
from factory_cli.ports.login import LoginStatus
from factory_cli.ports.runner import WorkerSpec

CONFIG = load_config(None)
SRC = Path(__file__).resolve().parent.parent / "plugins" / "factory" / "src"


class FakeProbe:
    def __init__(self, status: LoginStatus) -> None:
        self.value = status

    def status(self) -> LoginStatus:
        return self.value


GOOD = LoginStatus(True, "claude.ai", "")


def test_api_key_in_the_environment_is_refused_and_named() -> None:
    with pytest.raises(SubscriptionError, match="ANTHROPIC_API_KEY"):
        ensure_subscription({"ANTHROPIC_API_KEY": "x"}, ("ANTHROPIC_API_KEY",), FakeProbe(GOOD))


def test_missing_or_wrong_login_is_refused_with_the_cause() -> None:
    with pytest.raises(SubscriptionError, match="no Claude login"):
        ensure_subscription({}, ("ANTHROPIC_API_KEY",), FakeProbe(LoginStatus(False, "", "x")))
    with pytest.raises(SubscriptionError, match="api-key"):
        ensure_subscription({}, (), FakeProbe(LoginStatus(True, "api-key", "")))


def test_subscription_login_passes() -> None:
    ensure_subscription({}, ("ANTHROPIC_API_KEY",), FakeProbe(GOOD))


def test_login_status_is_parsed_from_the_cli_json() -> None:
    parsed = parse_status('warning\n{"loggedIn": true, "authMethod": "claude.ai"}')
    assert parsed == LoginStatus(True, "claude.ai", "")
    assert parse_status("garbage").logged_in is False


def test_worker_command_uses_the_resolved_model_and_turn_cap_and_no_api_key() -> None:
    runner = ClaudeCliRunner(
        CONFIG.runner, {"ANTHROPIC_API_KEY": "x", "PATH": "/bin"}, {"haiku": "claude-haiku-9"}
    )
    spec = WorkerSpec("T-001", "haiku", "low", "do it", "/w", "/w/log.json", 40)
    command = runner.command_for(spec)
    assert "claude-haiku-9" in command and command[command.index("--max-turns") + 1] == "40"
    assert "ANTHROPIC_API_KEY" not in runner.env
    assert clean_env({"A": "1", "B": "2"}, ("A",)) == {"B": "2"}


def test_normalization_makes_failures_that_differ_only_by_noise_hash_the_same() -> None:
    first = "2026-12-16T10:00:01Z FAILED /Users/a/work/tmpabc123/test.py::t in 0.12s at 0x7f12"
    second = "2026-12-16T11:30:59Z FAILED /private/var/x/tmpzzz999/test.py::t in 9.87s at 0x9a00"
    assert output_hash(first) == output_hash(second)
    assert output_hash(first) != output_hash("FAILED other test")
    assert "<time>" in normalize_output(first)


def failed_gate(tail: str) -> GateResult:
    command = CommandResult("make check", 1, tail, output_hash(tail))
    return GateResult("T-001", (command,), ())


def test_failure_hash_ignores_timestamps_in_the_output() -> None:
    first = failed_gate("12:00:01 boom in 1.2s")
    second = failed_gate("13:45:09 boom in 3.4s")
    assert failure_hash(first) == failure_hash(second)


def run_with(count: int, hash_value: str = "h") -> TicketRun:
    run = TicketRun("T-001")
    for _ in range(count):
        run = register_failure(run, hash_value)
    return run


def test_same_failure_twice_escalates_and_a_different_one_does_not() -> None:
    context = GuardContext(run_with(2), (), CONFIG.guards)
    assert [d.action for d in evaluate_guards(context)] == [GuardAction.ESCALATE_TICKET]
    changed = register_failure(run_with(1), "other")
    assert changed.repeat_count == 1
    assert evaluate_guards(GuardContext(changed, (), CONFIG.guards)) == []


def test_circuit_breaker_trips_after_consecutive_escalations_only() -> None:
    history = (TicketStatus.ESCALATED,) * 3
    decisions = evaluate_guards(GuardContext(TicketRun("T-009"), history, CONFIG.guards))
    assert [d.action for d in decisions] == [GuardAction.STOP_RUN]
    broken = (TicketStatus.ESCALATED, TicketStatus.READY_TO_MERGE, TicketStatus.ESCALATED)
    assert trailing_escalations(broken) == 1


def test_guard_thresholds_come_from_configuration(tmp_path: Path) -> None:
    file = tmp_path / "factory.yaml"
    file.write_text("guards:\n  repeat_failure_threshold: 4\n")
    guards = load_config(file).guards
    assert evaluate_guards(GuardContext(run_with(2), (), guards)) == []
    assert len(evaluate_guards(GuardContext(run_with(4), (), guards))) == 1


def progress(run: float = 0, ticket: float = 0, cost: float = 0) -> RunProgress:
    return RunProgress(run, {"T-001": ticket}, cost)


def test_limit_rules_name_the_limit_hit() -> None:
    limits = CONFIG.limits
    assert first_limit_hit(limits, progress()) is None
    hit = first_limit_hit(limits, progress(run=limits.max_minutes_per_run + 1))
    assert hit is not None and hit.limit == "max_minutes_per_run"
    ticket_hit = first_limit_hit(limits, progress(ticket=limits.max_minutes_per_ticket + 1))
    assert ticket_hit is not None and ticket_hit.limit == "max_minutes_per_ticket"


def test_budget_is_checked_only_when_configured() -> None:
    assert first_limit_hit(CONFIG.limits, progress(cost=999)) is None
    capped = CONFIG.limits.model_copy(update={"max_budget_usd": 1.0})
    hit = first_limit_hit(capped, progress(cost=2.0))
    assert hit is not None and hit.limit == "max_budget_usd"


def test_owned_file_matching_accepts_directories_and_rejects_neighbours() -> None:
    assert is_owned("src/auth/login.py", ("src/auth/",))
    assert not is_owned("src/authx/login.py", ("src/auth",))
    assert stray_files(("a.py", "b.py"), ("a.py",)) == ("b.py",)


def test_no_code_path_merges_pushes_or_deploys() -> None:
    pattern = re.compile(r"""["'](merge|push|deploy|pull-request)["']""")
    offenders = [
        path.name for path in SRC.rglob("*.py") if pattern.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_generated_and_run_files_are_not_stray() -> None:
    changed = ("a.py", "__pycache__/a.pyc", "uv.lock", ".factory/c/05_build/T-001/check.md")
    ignored = ("*__pycache__*", "uv.lock", ".factory/*/05_build/T-001/*")
    assert stray_files(changed, ("a.py",), ignored) == ()
    assert stray_files(("b.py",), ("a.py",), ignored) == ("b.py",)
