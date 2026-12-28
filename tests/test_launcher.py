import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

LAUNCHER = Path(__file__).parents[1] / "plugins" / "factory" / "bin" / "factory"
OLD_PYTHON = "#!/bin/sh\nexit 1\n"
GOOD_PYTHON = f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'


def add_command(folder: Path, name: str, text: str) -> None:
    path = folder / name
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


@pytest.fixture
def commands(tmp_path: Path) -> Path:
    folder = tmp_path / "commands"
    folder.mkdir()
    for name in ("cat", "dirname"):
        (folder / name).symlink_to(str(shutil.which(name)))
    add_command(folder, "python3", OLD_PYTHON)
    return folder


def guard(commands: Path, role: str | None, path: str) -> subprocess.CompletedProcess[str]:
    project = commands.parent
    data = {"tool_name": "Write", "tool_input": {"file_path": path}, "cwd": str(project)}
    call = data if role is None else {**data, "agent_type": role}
    environment = {**os.environ, "PATH": str(commands), "CLAUDE_PROJECT_DIR": str(project)}
    return subprocess.run(
        [str(LAUNCHER), "guard"],
        input=json.dumps(call),
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def test_old_python_blocks_a_factory_role(commands: Path) -> None:
    result = guard(commands, "factory:builder", "src/app.py")
    assert result.returncode == 2
    assert "Python 3.10" in result.stderr


def test_old_python_does_not_block_the_main_session(commands: Path) -> None:
    assert guard(commands, None, "src/app.py").returncode != 2


@pytest.mark.parametrize(("path", "code"), [("tests/test_app.py", 2), ("src/app.py", 0)])
def test_newer_python_is_used_when_python3_is_old(commands: Path, path: str, code: int) -> None:
    add_command(commands, "python3.12", GOOD_PYTHON)
    result = guard(commands, "factory:builder", path)
    assert result.returncode == code
    assert "cannot run" not in result.stderr
