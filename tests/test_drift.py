import subprocess
from pathlib import Path

import pytest
from factory.cli import main

TICKET = ".factory/tickets/story-a.md"


def git(root: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", *identity, *args], cwd=root, check=True, capture_output=True)


def commit(root: Path, path: str, title: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(title)
    git(root, "add", "-A")
    git(root, "commit", "-m", title)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    git(tmp_path, "init")
    commit(tmp_path, "src/old.py", "feat: old work")
    return tmp_path


def output_of(capsys: pytest.CaptureFixture[str], command: str) -> str:
    assert main([command]) == 0
    return capsys.readouterr().out


def test_code_commits_after_the_first_ticket_are_drift(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, "src/hero.py", "style: move the hero")
    report = output_of(capsys, "drift")
    assert "style: move the hero" in report
    assert "src/hero.py" in report
    assert "old work" not in report


def test_plan_changes_are_not_drift(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, "openspec/specs/a/spec.md", "docs: spec")
    assert output_of(capsys, "drift") == "no drift\n"


def test_sync_clears_the_drift_and_new_work_shows_again(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, "src/hero.py", "style: move the hero")
    output_of(capsys, "synced")
    assert output_of(capsys, "drift") == "no drift\n"
    (repo / "src/new.py").write_text("x")
    assert "src/new.py" in output_of(capsys, "drift")


def test_lost_marker_falls_back_to_the_first_ticket(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, "src/hero.py", "style: move the hero")
    output_of(capsys, "synced")
    git(repo, "commit", "--amend", "-m", "style: move the hero again")
    assert "style: move the hero again" in output_of(capsys, "drift")


def test_project_without_tickets_has_no_sync_point(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert "no sync point" in output_of(capsys, "drift")


@pytest.mark.parametrize(
    ("path", "risky"),
    [
        ("src/LoginForm.tsx", True),
        ("src/lib/auth.ts", True),
        ("src/app/api/book/route.ts", True),
        ("db/001_add_users.sql", True),
        ("src/Author.tsx", False),
        ("src/Hero.tsx", False),
    ],
)
def test_drift_marks_risky_files(
    repo: Path, capsys: pytest.CaptureFixture[str], path: str, risky: bool
) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, path, "feat: change")
    marked = output_of(capsys, "drift").split("risky (by name)")[1]
    assert (path in marked) is risky


def test_project_can_set_its_own_risky_names(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit(repo, TICKET, "docs: plan")
    commit(repo, ".factory/roles.json", '{"patterns": {"risky": "booking"}}')
    commit(repo, "src/booking.ts", "feat: change")
    assert "src/booking.ts" in output_of(capsys, "drift").split("risky (by name)")[1]
