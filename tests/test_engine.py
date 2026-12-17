from collections.abc import Mapping
from pathlib import Path

import pytest
from factory_cli.domain.run import RunStatus
from factory_cli.domain.ticket_state import TicketStatus
from helpers_rig import Rig, ScriptedRunner, init_repo, make_ticket

KINDS = ["fake", "cli"]


def rig(
    tmp_path: Path, kind: str, scripts: dict[str, list[str]] | None = None, extra: str = ""
) -> Rig:
    init_repo(tmp_path)
    return Rig(tmp_path, kind, scripts or {}, extra)


def statuses(engine: object) -> dict[str, TicketStatus]:
    return {tid: run.status for tid, run in engine.runs.items()}  # type: ignore[attr-defined]


def dispatches(tmp_path: Path) -> list[Mapping[str, object]]:
    from factory_cli.adapters.jsonl_records import JsonlRecords

    return [r for r in JsonlRecords(tmp_path).read_all("c1") if r.get("kind") == "dispatch"]


@pytest.mark.parametrize("kind", KINDS)
def test_two_ticket_graph_passes_with_dependency_and_one_worktree_each(
    tmp_path: Path, kind: str
) -> None:
    r = rig(tmp_path, kind)
    engine = r.build((make_ticket("T-001"), make_ticket("T-002", ("T-001",))))
    engine.run()
    assert statuses(engine) == {
        "T-001": TicketStatus.READY_TO_MERGE,
        "T-002": TicketStatus.READY_TO_MERGE,
    }
    first, second = engine.runs["T-001"], engine.runs["T-002"]
    assert first.worktree != second.worktree and first.branch != second.branch
    started = [d["ticket"] for d in dispatches(tmp_path)]
    assert started == ["T-001", "T-002"]


@pytest.mark.parametrize("kind", KINDS)
def test_dependent_worktree_starts_from_the_dependency_branch(tmp_path: Path, kind: str) -> None:
    r = rig(tmp_path, kind)
    engine = r.build((make_ticket("T-001"), make_ticket("T-002", ("T-001",))))
    engine.run()
    assert (tmp_path / engine.runs["T-002"].worktree / "T-001.txt").exists()


@pytest.mark.parametrize("kind", KINDS)
def test_parallel_cap_holds_and_no_worktree_is_shared(tmp_path: Path, kind: str) -> None:
    r = rig(tmp_path, kind, extra="limits:\n  max_parallel_workers: 3\n  stop_wait_seconds: 2\n")
    tickets = tuple(make_ticket(f"T-{n:03d}") for n in range(1, 11))
    engine = r.build(tickets)
    peak = 0
    engine.load_runs()
    while not engine.is_idle():
        engine.tick()
        peak = max(peak, len(engine.handles))
        engine.deps.clock.sleep(0.05)
    assert peak <= 3
    assert all(run.status is TicketStatus.READY_TO_MERGE for run in engine.runs.values())
    worktrees = [run.worktree for run in engine.runs.values()]
    assert len(set(worktrees)) == 10


@pytest.mark.parametrize("kind", KINDS)
def test_failing_gate_escalates_one_tier_then_passes(tmp_path: Path, kind: str) -> None:
    r = rig(tmp_path, kind, {"T-001": ["fail", "ok"]})
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    run = engine.runs["T-001"]
    assert run.status is TicketStatus.READY_TO_MERGE
    assert run.model == "sonnet" and run.retries == 1
    records = dispatches(tmp_path)
    assert [d["model"] for d in records] == ["haiku", "sonnet"]
    assert records[1]["origin"] == records[0]["id"] and records[1]["retry"] == 1


def test_stray_file_returns_the_ticket_to_build(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["stray", "ok"]})
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    assert engine.runs["T-001"].retries == 1
    gate = (tmp_path / ".factory" / "c1" / "06_gate" / "T-001" / "gate.json").read_text()
    assert '"passed": true' in gate


def test_top_tier_failure_escalates_to_a_person(tmp_path: Path) -> None:
    r = rig(
        tmp_path,
        "fake",
        {"T-001": ["fail", "fail", "fail"]},
        "guards:\n  repeat_failure_threshold: 9\n",
    )
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    run = engine.runs["T-001"]
    assert run.status is TicketStatus.ESCALATED
    assert [d["model"] for d in dispatches(tmp_path)] == ["haiku", "sonnet", "opus"]


def test_retry_cap_escalates(tmp_path: Path) -> None:
    extra = "limits:\n  max_retries_per_ticket: 1\nguards:\n  repeat_failure_threshold: 9\n"
    r = rig(tmp_path, "fake", {"T-001": ["fail", "fail", "fail"]}, extra)
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    assert engine.runs["T-001"].status is TicketStatus.ESCALATED
    assert "retry cap" in engine.runs["T-001"].reason
    assert len(dispatches(tmp_path)) == 2


def test_lost_worker_is_never_passed_and_is_retried_with_a_link(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["crash", "ok"]})
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    records = dispatches(tmp_path)
    assert [d["outcome"] for d in records] == ["lost", "passed"]
    assert records[1]["origin"] == records[0]["id"]
    assert engine.runs["T-001"].model == "haiku"


def test_every_settled_worker_is_released_even_when_it_failed(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["crash", "fail", "ok"]})
    engine = r.build((make_ticket("T-001"), make_ticket("T-002")))
    engine.run()
    runner = r.runner
    assert isinstance(runner, ScriptedRunner)
    assert sorted(runner.released) == sorted(f"w{n}" for n in range(1, runner.counter + 1))
    assert engine.handles == {}


def test_dependents_of_an_escalated_ticket_are_blocked(tmp_path: Path) -> None:
    extra = "limits:\n  max_retries_per_ticket: 0\n"
    r = rig(tmp_path, "fake", {"T-001": ["fail"]}, extra)
    engine = r.build((make_ticket("T-001"), make_ticket("T-002", ("T-001",))))
    engine.run()
    assert engine.runs["T-002"].status is TicketStatus.BLOCKED
    assert len(dispatches(tmp_path)) == 1


def test_ticket_with_two_changed_dependency_branches_is_escalated(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake")
    tickets = (make_ticket("T-001"), make_ticket("T-002"), make_ticket("T-003", ("T-001", "T-002")))
    engine = r.build(tickets)
    engine.run()
    third = engine.runs["T-003"]
    assert third.status is TicketStatus.ESCALATED
    assert "T-001, T-002" in third.reason


def test_model_override_on_a_ticket_is_used(tmp_path: Path) -> None:
    from dataclasses import replace

    r = rig(tmp_path, "fake")
    ticket = replace(make_ticket("T-001"), model_override="sonnet")
    engine = r.build((ticket,))
    engine.run()
    assert [d["model"] for d in dispatches(tmp_path)] == ["sonnet"]


def test_merge_needs_a_person_and_nothing_is_merged(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake")
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    ready = engine.runs["T-001"].status
    assert ready is TicketStatus.READY_TO_MERGE
    import subprocess

    main_files = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", "main"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert "T-001.txt" not in main_files
    engine.approve_merge("T-001", "reviewed")
    status_after: TicketStatus = engine.runs["T-001"].status
    assert status_after is TicketStatus.MERGE_APPROVED
    with pytest.raises(ValueError):
        engine.approve_merge("T-001", "again")


def test_closing_a_ticket_removes_its_worktree_and_branch(tmp_path: Path) -> None:
    import subprocess

    r = rig(tmp_path, "fake")
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    path = tmp_path / engine.runs["T-001"].worktree
    assert path.exists()
    engine.close_ticket("T-001", "merged")
    assert not path.exists()
    branches = subprocess.run(
        ["git", "branch"], cwd=tmp_path, capture_output=True, text=True, check=True
    ).stdout
    assert "T-001" not in branches
    listing = subprocess.run(
        ["git", "worktree", "list"], cwd=tmp_path, capture_output=True, text=True, check=True
    ).stdout
    assert "T-001" not in listing


def test_run_minutes_limit_pauses_and_starts_no_new_worker(tmp_path: Path) -> None:
    extra = "limits:\n  max_minutes_per_run: 0\n  max_parallel_workers: 1\n"
    r = rig(tmp_path, "fake", {}, extra)
    engine = r.build((make_ticket("T-001"), make_ticket("T-002")))
    engine.load_runs()
    engine.deps.clock.sleep(60)
    engine.tick()
    assert engine.state.status is RunStatus.PAUSED
    assert engine.handles == {}
    assert engine.runs["T-001"].status is TicketStatus.PENDING
    from factory_cli.adapters.jsonl_records import JsonlRecords

    limit_records = [x for x in JsonlRecords(tmp_path).read_all("c1") if x.get("kind") == "limit"]
    assert limit_records[0]["limit"] == "max_minutes_per_run"
    assert limit_records[0]["configured"] == 0


def test_resume_after_a_pause_records_both_events_in_order(tmp_path: Path) -> None:
    extra = "limits:\n  max_minutes_per_run: 0\n"
    r = rig(tmp_path, "fake", {}, extra)
    engine = r.build((make_ticket("T-001"),))
    engine.load_runs()
    engine.deps.clock.sleep(60)
    engine.tick()
    engine.limits = engine.limits.model_copy(update={"max_minutes_per_run": 999})
    engine.resume("raised the limit")
    engine.run()
    from factory_cli.adapters.jsonl_records import JsonlRecords

    events = [x["event"] for x in JsonlRecords(tmp_path).read_all("c1") if x.get("kind") == "limit"]
    assert events == ["limit_reached", "resumed"]
    assert engine.runs["T-001"].status is TicketStatus.READY_TO_MERGE


def test_a_limit_changed_in_configuration_changes_behavior(tmp_path: Path) -> None:
    extra = "limits:\n  max_parallel_workers: 1\n"
    r = rig(tmp_path, "fake", {}, extra)
    engine = r.build((make_ticket("T-001"), make_ticket("T-002")))
    engine.load_runs()
    engine.tick()
    assert len(engine.handles) == 1


def test_stop_confirms_exit_before_marking_lost(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["hang"]})
    engine = r.build((make_ticket("T-001"),))
    engine.load_runs()
    engine.tick()
    handle = engine.handles["T-001"]
    assert engine.stop_worker("T-001", handle) is True
    records = dispatches(tmp_path)
    assert records[0]["outcome"] == "lost"
    assert engine.handles == {}


def test_a_worker_that_lingers_after_stop_pauses_the_run(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["hang"]})
    engine = r.build((make_ticket("T-001"),))
    engine.load_runs()
    engine.tick()
    assert isinstance(r.runner, ScriptedRunner)
    r.runner.lingering = True
    handle = engine.handles["T-001"]
    assert engine.stop_worker("T-001", handle) is False
    assert engine.state.status is RunStatus.PAUSED
    assert "may still be running" in engine.state.reason
    assert "T-001" in engine.handles


def test_runner_port_has_no_abandon_operation() -> None:
    from factory_cli.adapters.claude_cli_runner import ClaudeCliRunner
    from factory_cli.ports.runner import Runner

    names = set(dir(ClaudeCliRunner)) | set(dir(Runner))
    assert not any("abandon" in name for name in names)


def test_a_subscription_rate_limit_pauses_the_run_and_is_not_a_failure(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["limit", "ok"]})
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    assert engine.state.status is RunStatus.PAUSED
    assert "usage limit" in engine.state.reason
    run = engine.runs["T-001"]
    assert run.status is TicketStatus.PENDING and run.retries == 0 and run.model == "haiku"
    engine.resume("window reset")
    engine.run()
    assert engine.runs["T-001"].status is TicketStatus.READY_TO_MERGE


def test_a_seeded_failing_ticket_trips_the_repeat_failure_guard(tmp_path: Path) -> None:
    r = rig(tmp_path, "fake", {"T-001": ["fail", "fail", "fail"]})
    engine = r.build((make_ticket("T-001"),))
    engine.run()
    run = engine.runs["T-001"]
    assert run.status is TicketStatus.ESCALATED and "failed the same way" in run.reason
    assert len(dispatches(tmp_path)) == 2


def test_a_run_of_escalated_tickets_trips_the_circuit_breaker(tmp_path: Path) -> None:
    scripts = {f"T-00{n}": ["fail", "fail"] for n in range(1, 6)}
    extra = "limits:\n  max_parallel_workers: 1\n"
    r = rig(tmp_path, "fake", scripts, extra)
    engine = r.build(tuple(make_ticket(f"T-00{n}") for n in range(1, 6)))
    state = engine.run()
    assert state.status is RunStatus.STOPPED and "in a row" in state.reason
    untouched = [t for t, run in engine.runs.items() if run.status is TicketStatus.PENDING]
    assert untouched == ["T-004", "T-005"]
    assert engine.runs["T-003"].status is TicketStatus.ESCALATED
