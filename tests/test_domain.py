import pytest
from factory_cli.domain.dispatch import Dispatch, Outcome
from factory_cli.domain.errors import DomainError
from factory_cli.domain.gate import CommandResult, GateResult
from factory_cli.domain.run import RunState, RunStatus
from factory_cli.domain.stage import DEFAULT_ORDER, Stage, folder_name
from factory_cli.domain.ticket import Ticket
from factory_cli.domain.verdict import Verdict, verdict_from_line


def make_ticket(**changes: object) -> Ticket:
    fields: dict[str, object] = {
        "id": "T-001",
        "title": "add parser",
        "criteria": ("parses a file",),
        "owned_files": ("src/parser.py",),
    }
    fields.update(changes)
    return Ticket(**fields)  # type: ignore[arg-type]


def make_dispatch(**changes: object) -> Dispatch:
    fields: dict[str, object] = {
        "id": "D-1",
        "stage": Stage.BUILD,
        "ticket_id": "T-001",
        "agent": "claude",
        "model": "haiku",
        "effort": "low",
        "started_at": "2026-01-01T00:00:00Z",
        "ended_at": None,
        "outcome": None,
    }
    fields.update(changes)
    return Dispatch(**fields)  # type: ignore[arg-type]


def test_valid_ticket() -> None:
    assert make_ticket().id == "T-001"


@pytest.mark.parametrize(
    "changes",
    [{"id": "ticket-1"}, {"title": "  "}, {"depends_on": ("T-001",)}],
)
def test_invalid_ticket_is_rejected(changes: dict[str, object]) -> None:
    with pytest.raises(DomainError):
        make_ticket(**changes)


def test_ticket_is_immutable() -> None:
    with pytest.raises(AttributeError):
        make_ticket().title = "other"  # type: ignore[misc]


def test_default_pipeline_order_and_folders() -> None:
    assert DEFAULT_ORDER == (Stage.PLAN, Stage.TICKETS, Stage.BUILD, Stage.GATE)
    assert folder_name(Stage.BUILD) == "05_build"


def test_gate_result_passes_only_when_clean() -> None:
    ok = CommandResult("make check", 0, "", "h")
    bad = CommandResult("make check", 1, "boom", "h2")
    assert GateResult("T-001", (ok,), ()).passed
    assert not GateResult("T-001", (ok, bad), ()).passed
    assert not GateResult("T-001", (ok,), ("stray.py",)).passed
    assert GateResult("T-001", (ok, bad), ()).failing_commands() == (bad,)


def test_empty_gate_command_is_rejected() -> None:
    with pytest.raises(DomainError):
        CommandResult(" ", 0, "", "h")


def test_run_state_rules() -> None:
    state = RunState("c1")
    assert state.status is RunStatus.RUNNING
    assert state.with_status(RunStatus.PAUSED, "limit").reason == "limit"
    with pytest.raises(DomainError):
        state.with_status(RunStatus.PAUSED)
    with pytest.raises(DomainError):
        RunState(" ")


def test_dispatch_rules() -> None:
    assert make_dispatch().retry == 0
    with pytest.raises(DomainError):
        make_dispatch(retry=-1)
    with pytest.raises(DomainError):
        make_dispatch(retry=1)
    with pytest.raises(DomainError):
        make_dispatch(ended_at="2026-01-01T00:01:00Z")
    assert make_dispatch(retry=1, origin="D-0").origin == "D-0"
    assert make_dispatch(ended_at="x", outcome=Outcome.LOST).outcome is Outcome.LOST


def test_verdict_round_trip_and_rules() -> None:
    assert verdict_from_line("pass") == Verdict(True)
    assert verdict_from_line("fail: tests red") == Verdict(False, "tests red")
    assert verdict_from_line("garbage").passed is False
    assert Verdict(False, "x").to_line() == "fail: x"
    with pytest.raises(DomainError):
        Verdict(False)
    with pytest.raises(DomainError):
        Verdict(True, "why")
