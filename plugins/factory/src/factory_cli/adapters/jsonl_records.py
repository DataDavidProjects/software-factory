import json
from collections.abc import Mapping
from pathlib import Path

from factory_cli.domain.records import assert_portable


class JsonlRecords:
    def __init__(self, project_root: Path) -> None:
        self.base = project_root / ".factory"

    def file(self, change_id: str) -> Path:
        return self.base / change_id / "records.jsonl"

    def append(self, change_id: str, record: Mapping[str, object]) -> None:
        assert_portable(record)
        target = self.file(change_id)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(dict(record), sort_keys=True) + "\n")

    def read_all(self, change_id: str) -> tuple[Mapping[str, object], ...]:
        target = self.file(change_id)
        if not target.exists():
            return ()
        lines = target.read_text(encoding="utf-8").splitlines()
        return tuple(json.loads(line) for line in lines if line.strip())
