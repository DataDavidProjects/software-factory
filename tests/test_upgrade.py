import stat
import subprocess
from pathlib import Path

import pytest
from factory_cli.cli import main
from factory_cli.compat import schema_note
from factory_cli.doctor_cmd import WARN, run_doctor
from factory_cli.init_cmd import run_init
from factory_cli.project import reminder_command
from factory_cli.project_config import ProjectConfig
from factory_cli.upgrade_cmd import run_upgrade

OLD_YAML = 'schema_version: 1\nfactory:\n  accepted_versions: ">=0.1.0,<0.2.0"\n'


def old_project(root: Path) -> Path:
    path = root / "factory.yaml"
    path.write_text(OLD_YAML)
    return path


def test_upgrade_shows_declines_and_changes_nothing(tmp_path: Path) -> None:
    path = old_project(tmp_path)
    shown: list[str] = []

    def decline(plan: str) -> bool:
        shown.append(plan)
        return False

    message = run_upgrade(tmp_path, decline)
    assert "runner.default" in shown[0] and "declined" in message
    assert path.read_text() == OLD_YAML


def test_upgrade_applies_after_confirmation(tmp_path: Path) -> None:
    path = old_project(tmp_path)
    message = run_upgrade(tmp_path, lambda _plan: True)
    text = path.read_text()
    assert "applied" in message
    assert "schema_version: 2" in text and "runner:\n  default: subagents" in text
    assert 'accepted_versions: ">=0.1.0,<0.2.0"' in text


def test_upgrade_twice_is_a_noop(tmp_path: Path) -> None:
    path = old_project(tmp_path)
    run_upgrade(tmp_path, lambda _plan: True)
    first = path.read_text()
    assert "nothing to upgrade" in run_upgrade(tmp_path, lambda _plan: True)
    assert path.read_text() == first


def test_cli_upgrade_without_yes_declines_on_empty_stdin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = old_project(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("builtins.input", lambda _prompt: (_ for _ in ()).throw(EOFError()))
    assert main(["upgrade"]) == 0
    assert "declined" in capsys.readouterr().out
    assert path.read_text() == OLD_YAML


def test_cli_upgrade_yes_applies(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = old_project(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert main(["upgrade", "--yes"]) == 0
    assert "schema_version: 2" in path.read_text()


def test_newer_project_schema_is_reported() -> None:
    note = schema_note(ProjectConfig(schema_version=3, accepted_versions=">=0.1.0"))
    assert note is not None and "newer" in note


def test_doctor_warns_when_project_schema_is_newer(tmp_path: Path) -> None:
    (tmp_path / "factory.yaml").write_text(OLD_YAML.replace("1", "3", 1))
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["schema"].status == WARN


def fake_claude(directory: Path, listing: str) -> Path:
    script = directory / "claude"
    script.write_text(f"#!/bin/sh\necho '{listing}'\n")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return directory


def run_reminder(tmp_path: Path, listing: str, project: Path) -> str:
    bin_dir = fake_claude(tmp_path, listing)
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "CLAUDE_PROJECT_DIR": str(project)}
    done = subprocess.run(
        ["sh", "-c", reminder_command()], env=env, capture_output=True, text=True, check=False
    )
    return done.stdout.strip()


def test_reminder_is_silent_when_plugin_is_installed_for_this_project(tmp_path: Path) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    listing = f'[{{"id":"factory@factory-market","scope":"project","projectPath":"{project}"}}]'
    assert run_reminder(tmp_path, listing, project) == ""


def test_reminder_prints_when_plugin_is_installed_for_another_project(tmp_path: Path) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    listing = '[{"id":"factory@factory-market","scope":"project","projectPath":"/elsewhere"}]'
    assert "plugin install factory@factory-market" in run_reminder(tmp_path, listing, project)


def test_reminder_is_silent_for_a_user_scope_install(tmp_path: Path) -> None:
    listing = '[{"id":"factory@factory-market","scope":"user"}]'
    assert run_reminder(tmp_path, listing, tmp_path) == ""


def test_init_template_matches_current_schema(tmp_path: Path) -> None:
    run_init(tmp_path, "owner/repo")
    assert "schema_version: 2" in (tmp_path / "factory.yaml").read_text()
