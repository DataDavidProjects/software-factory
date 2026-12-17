import json
import subprocess
from pathlib import Path

import pytest
from factory_cli.cli import main
from factory_cli.doctor_cmd import FAIL, OK, claude_compat, parse_version, run_doctor
from factory_cli.init_cmd import run_init
from factory_cli.marketplace import parse_source

SOURCE = "someone/software-factory"


def make_repo(root: Path) -> None:
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("print('hi')\n")
    (root / "AGENTS.md").write_text("# Agents\nExisting rule.\n")
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.json").write_text(
        json.dumps({"permissions": {"allow": ["Read"]}})
    )


def snapshot(root: Path) -> dict[str, str]:
    files = (path for path in root.rglob("*") if path.is_file())
    return {str(path.relative_to(root)): path.read_text() for path in files}


def test_init_adds_only_the_four_things(tmp_path: Path) -> None:
    make_repo(tmp_path)
    before = snapshot(tmp_path)
    run_init(tmp_path, SOURCE)
    after = snapshot(tmp_path)
    added = set(after) - set(before)
    changed = {name for name in before if before[name] != after[name]}
    outside_factory_dir = {name for name in added if not name.startswith(".factory/")}
    assert outside_factory_dir == {"factory.yaml", ".gitignore"}
    assert ".factory/.gitkeep" in added
    assert changed == {"AGENTS.md", ".claude/settings.json"}
    assert after["src/app.py"] == before["src/app.py"]


def test_init_keeps_existing_settings_and_agents(tmp_path: Path) -> None:
    make_repo(tmp_path)
    run_init(tmp_path, SOURCE)
    settings = json.loads((tmp_path / ".claude" / "settings.json").read_text())
    assert settings["permissions"] == {"allow": ["Read"]}
    assert settings["enabledPlugins"] == {"factory@factory-market": True}
    agents = (tmp_path / "AGENTS.md").read_text()
    assert agents.startswith("# Agents\nExisting rule.\n")
    assert "software factory" in agents


def test_init_is_idempotent(tmp_path: Path) -> None:
    make_repo(tmp_path)
    run_init(tmp_path, SOURCE)
    first = snapshot(tmp_path)
    report = run_init(tmp_path, SOURCE)
    assert snapshot(tmp_path) == first
    assert report.changed == []


def test_init_works_in_an_empty_repo(tmp_path: Path) -> None:
    run_init(tmp_path, SOURCE)
    assert (tmp_path / "AGENTS.md").read_text().count("software factory") == 1


def test_init_requires_a_source(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["init"]) == 2
    assert "--source" in capsys.readouterr().err


def test_parse_source_kinds(tmp_path: Path) -> None:
    assert parse_source("owner/repo") == {"source": "github", "repo": "owner/repo"}
    assert parse_source("https://example.com/r.git")["source"] == "git"
    assert parse_source(str(tmp_path))["source"] == "directory"


def test_doctor_reports_missing_setup(tmp_path: Path) -> None:
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["factory.yaml"].status == FAIL
    assert results["marketplace"].status == FAIL


def test_doctor_passes_after_init(tmp_path: Path) -> None:
    run_init(tmp_path, SOURCE)
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["factory.yaml"].status == OK
    assert results["marketplace"].status == OK


def test_claude_compat_names_both_versions() -> None:
    result = claude_compat("2.0.0 (Claude Code)", ">=2.1.275")
    assert result.status == FAIL
    assert "2.0.0" in result.detail and "2.1.275" in result.detail


def test_claude_compat_missing_cli_is_warning() -> None:
    assert claude_compat(None, ">=2.1.275").status == "warn"


def test_parse_version() -> None:
    assert parse_version("2.1.346 (Claude Code)") == (2, 1, 346)
    assert parse_version("none") is None


def test_upgrade_is_a_noop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    run_init(tmp_path, SOURCE)
    before = snapshot(tmp_path)
    assert main(["upgrade"]) == 0
    assert snapshot(tmp_path) == before


def test_bin_init_in_scratch_copy(tmp_path: Path) -> None:
    make_repo(tmp_path)
    plugin_bin = Path(__file__).resolve().parent.parent / "plugins" / "factory" / "bin" / "factory"
    done = subprocess.run(
        [str(plugin_bin), "init", "--source", SOURCE],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0
    assert "claude plugin install factory@factory-market --scope project" in done.stdout


def test_init_ignored_worktrees_are_not_added_by_git_add(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    for args in (
        ["config", "user.email", "t" + "@" + "example.invalid"],
        ["config", "user.name", "t"],
    ):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)
    run_init(tmp_path, SOURCE)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "adopt"], cwd=tmp_path, check=True)
    worktree = tmp_path / ".factory" / "worktrees" / "c1-T-001"
    subprocess.run(
        ["git", "worktree", "add", "-q", "-b", "b", str(worktree)], cwd=tmp_path, check=True
    )
    (worktree / "x.txt").write_text("x\n")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert "worktrees" not in staged


def test_doctor_reports_a_missing_cli(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("shutil.which", lambda name: None)
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["git CLI"].status == FAIL and results["openspec CLI"].status == FAIL
