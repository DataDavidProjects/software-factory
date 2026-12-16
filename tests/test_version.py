import json
import subprocess
from pathlib import Path

import pytest
from factory_cli.cli import main
from factory_cli.version import ManifestError, installed_version

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "factory"


def write_manifest(root: Path, version: str) -> None:
    manifest_dir = root / ".claude-plugin"
    manifest_dir.mkdir(parents=True)
    (manifest_dir / "plugin.json").write_text(json.dumps({"version": version}))


def test_reads_version_from_manifest(tmp_path: Path) -> None:
    write_manifest(tmp_path, "1.2.3")
    assert installed_version(tmp_path) == "1.2.3"


def test_missing_manifest_raises(tmp_path: Path) -> None:
    with pytest.raises(ManifestError):
        installed_version(tmp_path)


def test_main_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["--version"])
    assert code == 0
    assert capsys.readouterr().out.strip() == installed_version()


def test_unknown_command_is_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["nope"]) == 2
    assert "usage" in capsys.readouterr().err


def test_bin_runs_from_another_directory(tmp_path: Path) -> None:
    result = subprocess.run(
        [str(PLUGIN / "bin" / "factory"), "--version"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == installed_version()


def test_manifest_version_is_semver() -> None:
    parts = installed_version().split(".")
    assert len(parts) == 3 and all(part.isdigit() for part in parts)
