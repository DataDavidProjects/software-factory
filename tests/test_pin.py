import json
from pathlib import Path

import pytest
from factory_cli.cli import main
from factory_cli.doctor_cmd import FAIL, OK, WARN, run_doctor
from factory_cli.init_cmd import run_init
from factory_cli.session_cmd import session_notes
from factory_cli.version import installed_version
from factory_cli.version_range import RangeError, in_range


def write_yaml(root: Path, schema: int, accepted: str) -> None:
    text = f'schema_version: {schema}\nfactory:\n  accepted_versions: "{accepted}"\n'
    (root / "factory.yaml").write_text(text)


@pytest.mark.parametrize(
    ("version", "spec", "expected"),
    [
        ("0.1.0", ">=0.1.0,<0.2.0", True),
        ("0.2.0", ">=0.1.0,<0.2.0", False),
        ("0.0.9", ">=0.1.0", False),
        ("1.2.3", "==1.2.3", True),
    ],
)
def test_in_range(version: str, spec: str, expected: bool) -> None:
    assert in_range(version, spec) is expected


def test_bad_range_raises() -> None:
    with pytest.raises(RangeError):
        in_range("1.0.0", "1.0.0")


def test_check_passes_inside_range(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    write_yaml(tmp_path, 2, ">=0.1.0,<0.2.0")
    assert main(["check"]) == 0
    assert "ok" in capsys.readouterr().out


def test_check_stops_outside_range_and_names_versions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    write_yaml(tmp_path, 1, ">=9.0.0")
    assert main(["check"]) == 1
    error = capsys.readouterr().err
    assert installed_version() in error and ">=9.0.0" in error


def test_upgrade_is_also_stopped_outside_range(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    write_yaml(tmp_path, 1, ">=9.0.0")
    assert main(["upgrade"]) == 1


def test_check_without_factory_yaml_stops(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["check"]) == 1
    assert "factory init" in capsys.readouterr().err


def test_doctor_flags_out_of_range_pin(tmp_path: Path) -> None:
    write_yaml(tmp_path, 1, ">=9.0.0")
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["version pin"].status == FAIL


def test_doctor_pin_ok_after_init(tmp_path: Path) -> None:
    run_init(tmp_path, "owner/repo")
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["version pin"].status == OK
    assert results["schema"].status == OK


def test_session_start_reports_nothing_without_factory_yaml(tmp_path: Path) -> None:
    assert session_notes(tmp_path) == []


def test_session_start_reports_old_schema(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("factory_cli.compat.PLUGIN_SCHEMA_VERSION", 3)
    write_yaml(tmp_path, 1, ">=0.1.0")
    notes = session_notes(tmp_path)
    assert any("factory upgrade" in note for note in notes)
    results = {result.name: result for result in run_doctor(tmp_path)}
    assert results["schema"].status == WARN


def test_session_start_reports_out_of_range(tmp_path: Path) -> None:
    write_yaml(tmp_path, 1, ">=9.0.0")
    assert any("requires >=9.0.0" in note for note in session_notes(tmp_path))


def test_init_writes_reminder_hook_once(tmp_path: Path) -> None:
    run_init(tmp_path, "owner/repo")
    run_init(tmp_path, "owner/repo")
    settings = json.loads((tmp_path / ".claude" / "settings.json").read_text())
    entries = settings["hooks"]["SessionStart"]
    assert len(entries) == 1
    command = entries[0]["hooks"][0]["command"]
    assert "factory@factory-market" in command and "plugin" in command
