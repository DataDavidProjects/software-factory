import json
import subprocess
from pathlib import Path

import pytest
from factory.config import Config
from factory.mutation import run_batch
from factory.rules import Call, decide
from factory.table import Table, load_table
from factory.tally import tally
from factory.tokens import summarize

PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "factory"


def table_with_remote(tmp_path: Path) -> Table:
    folder = tmp_path / ".factory"
    folder.mkdir()
    extra = {"patterns": {"remote": "db push|--linked"}, "everyone": {"command_deny": ["remote"]}}
    (folder / "roles.json").write_text(json.dumps(extra))
    return load_table(PLUGIN_ROOT, tmp_path)


def call(role: str, tool: str, path: str = "", command: str = "") -> Call:
    return Call(f"factory:{role}", tool, path, command)


@pytest.mark.parametrize(
    ("role", "tool", "path", "blocked"),
    [
        ("proposer", "Write", "/r/slices/1/proposals.json", False),
        ("proposer", "Write", "/r/slices/1/retro.md", True),
        ("retro", "Write", "/r/slices/1/findings.json", False),
        ("retro", "Write", "/r/slices/1/proposals.json", True),
        ("improver", "Edit", "/r/.claude/agents/slice-builder.md", False),
        ("improver", "Edit", "/r/.factory/roles.json", True),
        ("improver", "Edit", "/r/.claude/hooks/guard.sh", True),
        ("improver", "Edit", "/r/src/app.py", True),
        ("ux", "Write", "/r/openspec/changes/x/slices/1/ux.md", False),
        ("ux", "Write", "/r/src/app.py", True),
    ],
)
def test_new_roles(tmp_path: Path, role: str, tool: str, path: str, blocked: bool) -> None:
    table = table_with_remote(tmp_path)
    assert decide(table, call(role, tool, path)).blocked is blocked


@pytest.mark.parametrize(
    ("role", "command", "blocked"),
    [
        ("builder", "supabase db push", True),
        ("tester", "ls --linked", True),
        ("builder", "ls tests && echo x > out.txt", False),
        ("builder", "echo x > tests/a.py && ls", True),
        ("builder", "pytest tests/ 2>&1 | tail -3", False),
        ("builder", "pytest > /dev/null", False),
        ("retro", "git log --stat", False),
    ],
)
def test_shell_segments_and_project_denies(
    tmp_path: Path, role: str, command: str, blocked: bool
) -> None:
    table = table_with_remote(tmp_path)
    assert decide(table, call(role, "Bash", command=command)).blocked is blocked


def test_tokens_count_each_message_once() -> None:
    usage = {"input_tokens": 10, "output_tokens": 5}
    message = {"id": "m1", "model": "haiku", "usage": usage}
    entries: list[dict[str, object]] = [
        {"message": message, "timestamp": "2026-01-01T00:00:00Z"},
        {"message": message, "timestamp": "2026-01-01T00:00:02Z"},
    ]
    result = summarize(entries)
    assert result["processed_tokens"] == 15
    assert result["output_tokens"] == 5
    assert result["wall_ms"] == 2000
    assert result["model"] == "haiku"


def write_vote(folder: Path, name: str, verdict: str, veto: bool = False) -> None:
    body = {"verdict": verdict, "security_veto": veto, "findings": []}
    (folder / f"review-{name}.json").write_text(json.dumps(body))


def test_tally_passes_only_when_every_check_is_clean(tmp_path: Path) -> None:
    for name in "abc":
        write_vote(tmp_path, name, "PASS")
    assert tally(tmp_path, 0, ("a", "b", "c")) == []
    assert tally(tmp_path, 1, ("a", "b", "c")) == ["mutation run is not clean"]


def test_tally_fails_on_missing_verdict_and_veto(tmp_path: Path) -> None:
    write_vote(tmp_path, "a", "PASS")
    write_vote(tmp_path, "b", "PASS", veto=True)
    reasons = tally(tmp_path, 0, ("a", "b", "c"))
    assert "only 2 of 3 reviewers say PASS" in reasons
    assert "security veto" in reasons


def run_git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def make_patch(root: Path, patches: Path, name: str, file: str, text: str) -> None:
    (root / file).write_text(text)
    diff = subprocess.run(
        ["git", "diff"], cwd=root, check=True, capture_output=True, text=True
    ).stdout
    (patches / name).write_text(diff)
    run_git(root, "checkout", ".")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    run_git(root, "init", "-q")
    run_git(root, "config", "user.email", "t" + "@" + "example.invalid")
    run_git(root, "config", "user.name", "t")
    (root / "rule.txt").write_text("ok\n")
    (root / "notes.txt").write_text("notes\n")
    run_git(root, "add", ".")
    run_git(root, "commit", "-qm", "base")
    return root


def test_mutation_batch_reports_killed_survivor_and_control(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    patches = tmp_path / "patches"
    patches.mkdir()
    make_patch(repo, patches, "a-kill.patch", "rule.txt", "bad\n")
    make_patch(repo, patches, "a-survive.patch", "notes.txt", "changed\n")
    make_patch(repo, patches, "a-control.noop.patch", "notes.txt", "noop\n")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    config = Config(test_command="grep -q '^ok$' rule.txt")
    code = run_batch(repo, patches, config)
    report = json.loads((patches / "report.json").read_text())
    assert code == 1
    assert report["summary"] == {
        "patches": 3,
        "killed": 1,
        "survived": 1,
        "unapplied": 0,
        "control": "green",
    }
    survivors = [row["patch"] for row in report["rows"] if row["problem"]]
    assert survivors == ["a-survive.patch"]


def test_identical_patches_run_once_and_share_the_result(repo: Path, tmp_path: Path) -> None:
    patches = tmp_path / "patches"
    patches.mkdir()
    make_patch(repo, patches, "a-one.patch", "rule.txt", "bad\n")
    make_patch(repo, patches, "b-one.patch", "rule.txt", "bad\n")
    make_patch(repo, patches, "a-control.noop.patch", "notes.txt", "noop\n")
    config = Config(test_command="grep -q '^ok$' rule.txt")
    assert run_batch(repo, patches, config) == 0
    report = json.loads((patches / "report.json").read_text())
    assert report["summary"]["killed"] == 2
