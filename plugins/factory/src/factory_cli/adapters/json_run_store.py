import json
import os
import tempfile
from pathlib import Path

from factory_cli.domain.run import RunState, RunStatus


class JsonRunStore:
    def __init__(self, project_root: Path) -> None:
        self.base = project_root / ".factory"

    def path(self, change_id: str, relative: str) -> Path:
        return self.base / change_id / relative

    def exists(self, change_id: str, relative: str) -> bool:
        return self.path(change_id, relative).exists()

    def read_text(self, change_id: str, relative: str) -> str | None:
        target = self.path(change_id, relative)
        return target.read_text(encoding="utf-8") if target.is_file() else None

    def write_text(self, change_id: str, relative: str, text: str) -> None:
        write_atomic(self.path(change_id, relative), text)

    def remove(self, change_id: str, relative: str) -> None:
        target = self.path(change_id, relative)
        if target.is_dir():
            remove_tree(target)
        elif target.exists():
            target.unlink()

    def read_run(self, change_id: str) -> RunState | None:
        text = self.read_text(change_id, "run.json")
        if text is None:
            return None
        data = json.loads(text)
        return RunState(data["change_id"], RunStatus(data["status"]), data.get("reason", ""))

    def write_run(self, state: RunState) -> None:
        body = {
            "v": 1,
            "change_id": state.change_id,
            "status": state.status.value,
            "reason": state.reason,
        }
        self.write_text(state.change_id, "run.json", json.dumps(body, indent=2) + "\n")


def remove_tree(folder: Path) -> None:
    for child in sorted(folder.rglob("*"), reverse=True):
        child.rmdir() if child.is_dir() else child.unlink()
    folder.rmdir()


def write_atomic(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(dir=target.parent, prefix=".tmp-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.replace(temp_name, target)
    except BaseException:
        Path(temp_name).unlink(missing_ok=True)
        raise
