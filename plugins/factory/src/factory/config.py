import json
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass(frozen=True)
class Config:
    test_command: str = ""
    reset_command: str = ""
    targeted_command: str = ""
    base_ref: str = "HEAD"
    knowledge: str = ""


def load_config(project_root: Path) -> Config:
    path = project_root / ".factory" / "config.json"
    if not path.exists():
        return Config()
    raw = json.loads(path.read_text(encoding="utf-8"))
    names = [field.name for field in fields(Config)]
    known = {name: str(raw[name]) for name in names if name in raw}
    return Config(**known)
