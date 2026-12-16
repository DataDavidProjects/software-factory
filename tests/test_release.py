import json
import subprocess
from datetime import date
from pathlib import Path

import pytest

from release.changelog import group_subjects, prepend_section, render_section
from release.cli import command_tag
from release.hygiene import scan_repository
from release.steps import ReleaseCheck
from release.versions import VersionError, drift_problems, set_version, tag_name

HOME = "/Users" + "/someone/"
EMAIL = "me" + "@gmail.com"
TOKEN = "sk-" + "ant-abcdefghijklmnop"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def make_repo(root: Path, plugin_version: str = "0.1.0", log_version: str = "0.1.0") -> None:
    git(root, "init", "-q")
    git(root, "config", "user.email", "t@example.com")
    git(root, "config", "user.name", "t")
    (root / "release").mkdir()
    (root / "release" / "versions.json").write_text(
        json.dumps(
            {"json_fields": [{"file": "p.json", "key": "version"}], "changelog": "CHANGELOG.md"}
        )
    )
    (root / "p.json").write_text(json.dumps({"version": plugin_version}))
    (root / "CHANGELOG.md").write_text(f"# Changelog\n\n## [{log_version}] - 2026-01-01\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "feat: start")


def test_clean_repo_has_no_findings(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert scan_repository(tmp_path) == []


def test_seeded_home_path_fails_and_names_file_and_line(tmp_path: Path) -> None:
    make_repo(tmp_path)
    (tmp_path / "notes.md").write_text(f"ok\nsee {HOME}project/file\n")
    git(tmp_path, "add", "-A")
    findings = scan_repository(tmp_path)
    assert [(f.path, f.line, f.rule) for f in findings] == [("notes.md", 2, "home path")]


def test_placeholder_paths_and_example_emails_pass(tmp_path: Path) -> None:
    make_repo(tmp_path)
    (tmp_path / "doc.md").write_text("path /Users/<name>/x and a@example.com\n")
    git(tmp_path, "add", "-A")
    assert scan_repository(tmp_path) == []


def test_email_token_and_run_record_fail(tmp_path: Path) -> None:
    make_repo(tmp_path)
    (tmp_path / "a.md").write_text(f"mail {EMAIL}\n")
    (tmp_path / "b.md").write_text(f"key {TOKEN}\n")
    (tmp_path / ".factory" / "runs").mkdir(parents=True)
    (tmp_path / ".factory" / "runs" / "r1.json").write_text("{}")
    git(tmp_path, "add", "-A", "-f")
    rules = {f.rule for f in scan_repository(tmp_path)}
    assert rules == {"email address", "token pattern", "run record"}


def test_untracked_files_are_not_scanned(tmp_path: Path) -> None:
    make_repo(tmp_path)
    (tmp_path / "local.md").write_text(f"{HOME}x\n")
    assert scan_repository(tmp_path) == []


def test_drift_detected(tmp_path: Path) -> None:
    make_repo(tmp_path, plugin_version="0.2.0", log_version="0.1.0")
    assert len(drift_problems(tmp_path)) == 2


def test_no_drift_when_equal(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert drift_problems(tmp_path) == []


def test_set_version_updates_fields_and_rejects_bad_input(tmp_path: Path) -> None:
    make_repo(tmp_path)
    set_version(tmp_path, "0.3.0")
    assert json.loads((tmp_path / "p.json").read_text())["version"] == "0.3.0"
    with pytest.raises(VersionError):
        set_version(tmp_path, "v1")


def failing(name: str) -> ReleaseCheck:
    return ReleaseCheck(name, lambda: "broken")


def passing(name: str) -> ReleaseCheck:
    return ReleaseCheck(name, lambda: None)


def tags(root: Path) -> list[str]:
    done = subprocess.run(["git", "tag"], cwd=root, capture_output=True, text=True, check=True)
    return done.stdout.split()


def test_failing_check_blocks_the_tag(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert command_tag(tmp_path, [passing("a"), failing("hygiene")]) == 1
    assert tags(tmp_path) == []


def test_all_checks_passing_creates_the_tag(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert command_tag(tmp_path, [passing("a"), passing("b")]) == 0
    assert tags(tmp_path) == [tag_name("0.1.0")]


def test_changelog_groups_conventional_commits() -> None:
    grouped = group_subjects(["feat(x): add a", "fix: repair b", "chore: skip", "not conventional"])
    assert grouped == {"Features": ["add a"], "Fixes": ["repair b"]}
    section = render_section("0.2.0", grouped, date(2026, 1, 2))
    assert "## [0.2.0] - 2026-01-02" in section and "- add a" in section


def test_prepend_section_keeps_older_entries(tmp_path: Path) -> None:
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n\n## [0.1.0] - 2026-01-01\n")
    prepend_section(tmp_path, "CHANGELOG.md", "## [0.2.0] - 2026-01-02\n\n")
    text = (tmp_path / "CHANGELOG.md").read_text()
    assert text.index("0.2.0") < text.index("0.1.0")
