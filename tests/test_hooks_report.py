import io
import json
import subprocess
from pathlib import Path

import pytest
from factory_cli.application.report import build_report
from factory_cli.application.ticket_file import render_ticket
from factory_cli.cli import main
from factory_cli.domain.ticket import Ticket


def init_repo(root: Path) -> None:
    for args in (
        ["init", "-q", "-b", "main"],
        ["config", "user.email", "t" + "@" + "example.invalid"],
        ["config", "user.name", "t"],
    ):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
    (root / "README.md").write_text("x\n")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", "i"], cwd=root, check=True, capture_output=True)


def worker_worktree(root: Path, gate_command: str) -> Path:
    init_repo(root)
    (root / "factory.yaml").write_text(f'gates:\n  commands: ["{gate_command}"]\n')
    ticket = Ticket("T-001", "t", ("works",), ("a.txt",))
    folder = root / ".factory" / "c1" / "03_tickets"
    folder.mkdir(parents=True)
    (folder / "T-001.md").write_text(render_ticket(ticket))
    worktree = root / ".factory" / "worktrees" / "c1-T-001"
    subprocess.run(
        ["git", "worktree", "add", "-q", "-b", "b1", str(worktree), "main"], cwd=root, check=True
    )
    (worktree / "a.txt").write_text("work\n")
    return worktree


def run_hook(monkeypatch: pytest.MonkeyPatch, worktree: Path, style: str) -> int:
    monkeypatch.chdir(worktree)
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({"cwd": str(worktree)})))
    return main(["gate", "--hook", style])


def test_worker_claiming_done_with_a_failing_gate_is_blocked_by_subagent_stop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    worktree = worker_worktree(tmp_path, "false")
    assert run_hook(monkeypatch, worktree, "subagent-stop") == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["decision"] == "block" and "command failed: false" in payload["reason"]


def test_task_completed_blocks_with_exit_code_2_and_a_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    worktree = worker_worktree(tmp_path, "false")
    assert run_hook(monkeypatch, worktree, "task-completed") == 2
    assert "factory gate failed" in capsys.readouterr().err


def test_a_passing_gate_lets_the_worker_finish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    worktree = worker_worktree(tmp_path, "true")
    assert run_hook(monkeypatch, worktree, "subagent-stop") == 0
    assert capsys.readouterr().out == ""


def test_a_stray_file_blocks_the_worker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    worktree = worker_worktree(tmp_path, "true")
    (worktree / "stray.py").write_text("x\n")
    assert run_hook(monkeypatch, worktree, "task-completed") == 2
    assert "stray.py" in capsys.readouterr().err


def test_sessions_outside_a_factory_worktree_are_never_blocked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    init_repo(tmp_path)
    assert run_hook(monkeypatch, tmp_path, "subagent-stop") == 0
    assert run_hook(monkeypatch, tmp_path, "task-completed") == 0


def test_report_counts_per_stage_and_ticket() -> None:
    records: list[dict[str, object]] = [
        {
            "kind": "dispatch",
            "stage": "build",
            "ticket": "T-001",
            "retry": 0,
            "started_at": "2026-01-01T00:00:00Z",
            "ended_at": "2026-01-01T00:01:00Z",
        },
        {
            "kind": "dispatch",
            "stage": "build",
            "ticket": "T-001",
            "retry": 1,
            "started_at": "2026-01-01T00:01:00Z",
            "ended_at": "2026-01-01T00:03:00Z",
        },
        {"kind": "decision", "decision": "escalate_to_person", "artifact": "T-002"},
        {"kind": "decision", "decision": "reject", "artifact": "01_plan"},
    ]
    report = build_report(records)
    assert "build: dispatches 2, retries 1, rejections 0, escalations 1, wall 180s" in report
    assert "T-001: dispatches 2, retries 1" in report
    assert "plan: dispatches 0, retries 0, rejections 1" in report
