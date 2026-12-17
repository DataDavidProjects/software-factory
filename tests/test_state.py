import json
import os
from pathlib import Path

import pytest
from factory_cli.adapters.json_run_store import JsonRunStore
from factory_cli.adapters.jsonl_records import JsonlRecords
from factory_cli.adapters.openspec_cli import OpenSpecCli
from factory_cli.application import approval
from factory_cli.application.plan_stage import run_plan_check
from factory_cli.application.starting import refuse_start
from factory_cli.application.status import settle_stage, stage_status
from factory_cli.domain.errors import DomainError
from factory_cli.domain.run import RunState, RunStatus
from factory_cli.domain.stage import DEFAULT_ORDER, Stage, StageStatus
from factory_cli.ports.spec_tool import SpecResult

CHANGE = "c1"


class FixedClock:
    def now(self) -> str:
        return "2026-01-01T00:00:00Z"

    def monotonic(self) -> float:
        return 0.0

    def sleep(self, seconds: float) -> None:
        return None


class FakeSpecTool:
    def __init__(self, valid: bool, message: str = "") -> None:
        self.result = SpecResult(valid, message)

    def validate(self, change_id: str) -> SpecResult:
        return self.result


def test_run_state_round_trip(tmp_path: Path) -> None:
    store = JsonRunStore(tmp_path)
    store.write_run(RunState(CHANGE, RunStatus.PAUSED, "limit"))
    assert store.read_run(CHANGE) == RunState(CHANGE, RunStatus.PAUSED, "limit")
    assert JsonRunStore(tmp_path).read_run("other") is None


def test_interrupted_write_leaves_previous_state_intact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = JsonRunStore(tmp_path)
    store.write_text(CHANGE, "01_plan/check.md", "pass\n")

    def boom(*_args: object) -> None:
        raise OSError("disk gone")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError):
        store.write_text(CHANGE, "01_plan/check.md", "fail: new\n")
    assert store.read_text(CHANGE, "01_plan/check.md") == "pass\n"
    leftovers = [p.name for p in (tmp_path / ".factory" / CHANGE / "01_plan").iterdir()]
    assert leftovers == ["check.md"]


def test_status_comes_from_files_only(tmp_path: Path) -> None:
    store = JsonRunStore(tmp_path)
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.MISSING
    store.write_text(CHANGE, "01_plan/brief.md", "x")
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.RUNNING
    store.write_text(CHANGE, "01_plan/check.md", "pass\n")
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.PASSED
    store.write_text(CHANGE, "01_plan/check.md", "fail: bad\n")
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.FAILED
    store.remove(CHANGE, "01_plan")
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.MISSING


def test_stage_without_a_check_is_a_failure(tmp_path: Path) -> None:
    store = JsonRunStore(tmp_path)
    store.write_text(CHANGE, "01_plan/brief.md", "x")
    verdict = settle_stage(store, CHANGE, Stage.PLAN)
    assert not verdict.passed
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.FAILED


@pytest.mark.parametrize("stage", [Stage.TICKETS, Stage.BUILD, Stage.GATE])
def test_every_skip_is_refused_and_names_the_missing_stage(tmp_path: Path, stage: Stage) -> None:
    store = JsonRunStore(tmp_path)
    message = refuse_start(store, CHANGE, stage, DEFAULT_ORDER)
    assert message is not None
    previous = DEFAULT_ORDER[DEFAULT_ORDER.index(stage) - 1]
    assert previous.value in message


def test_first_stage_may_start(tmp_path: Path) -> None:
    assert refuse_start(JsonRunStore(tmp_path), CHANGE, Stage.PLAN, DEFAULT_ORDER) is None


def test_plan_check_passes_and_fails_through_the_port(tmp_path: Path) -> None:
    store = JsonRunStore(tmp_path)
    assert run_plan_check(store, FakeSpecTool(True), CHANGE).passed
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.PASSED
    verdict = run_plan_check(store, FakeSpecTool(False, "Change is invalid\nmore"), CHANGE)
    assert verdict.reason == "Change is invalid"
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.FAILED


def test_openspec_adapter_validates_a_real_change(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parent.parent
    good = OpenSpecCli(repo_root).validate("add-factory-evals")
    bad = OpenSpecCli(tmp_path).validate("nothing")
    assert good.valid and not bad.valid


def approved_store(tmp_path: Path) -> tuple[JsonRunStore, JsonlRecords]:
    store = JsonRunStore(tmp_path)
    run_plan_check(store, FakeSpecTool(True), CHANGE)
    approval.request_plan_approval(store, CHANGE)
    return store, JsonlRecords(tmp_path)


def test_no_tickets_worker_starts_before_approval(tmp_path: Path) -> None:
    store, records = approved_store(tmp_path)
    assert store.read_run(CHANGE) == RunState(CHANGE, RunStatus.WAITING_APPROVAL)
    refusal = refuse_start(store, CHANGE, Stage.TICKETS, DEFAULT_ORDER)
    assert refusal is not None and "not approved" in refusal
    approval.approve_plan(store, records, FixedClock(), CHANGE, "looks right")
    assert refuse_start(store, CHANGE, Stage.TICKETS, DEFAULT_ORDER) is None
    assert records.read_all(CHANGE)[0]["decision"] == "approve"


def test_rejection_stores_notes_and_allows_a_rerun(tmp_path: Path) -> None:
    store, records = approved_store(tmp_path)
    approval.reject_plan(store, records, FixedClock(), CHANGE, "too big")
    assert store.read_text(CHANGE, "01_plan/rejections/1.md") == "too big\n"
    assert stage_status(store, CHANGE, Stage.PLAN) is StageStatus.RUNNING
    assert store.read_run(CHANGE) == RunState(CHANGE, RunStatus.RUNNING)


def test_approving_when_not_waiting_is_refused(tmp_path: Path) -> None:
    store = JsonRunStore(tmp_path)
    with pytest.raises(approval.ApprovalError):
        approval.approve_plan(store, JsonlRecords(tmp_path), FixedClock(), CHANGE, "x")


def test_records_are_append_only_json_lines(tmp_path: Path) -> None:
    records = JsonlRecords(tmp_path)
    records.append(CHANGE, {"v": 1, "kind": "x", "n": 1})
    records.append(CHANGE, {"v": 1, "kind": "x", "n": 2})
    lines = (tmp_path / ".factory" / CHANGE / "records.jsonl").read_text().splitlines()
    assert [json.loads(line)["n"] for line in lines] == [1, 2]


def test_records_refuse_absolute_paths_and_secrets(tmp_path: Path) -> None:
    records = JsonlRecords(tmp_path)
    home = "/Users" + "/someone/repo"
    with pytest.raises(DomainError):
        records.append(CHANGE, {"worktree": home})
    with pytest.raises(DomainError):
        records.append(CHANGE, {"note": {"nested": ["sk-" + "ant-abcdefghijklmnop"]}})
    assert records.read_all(CHANGE) == ()
    records.append(CHANGE, {"worktree": ".factory/worktrees/T-001"})
