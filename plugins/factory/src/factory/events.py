import json
from datetime import datetime, timezone
from pathlib import Path


def events_path(project_root: Path) -> Path:
    return project_root / ".factory" / "events.jsonl"


def build_event(event: str, role: str, detail: dict[str, object]) -> dict[str, object]:
    stamp = datetime.now(timezone.utc).isoformat()
    return {"ts": stamp, "event": event, "role": role, "detail": detail}


def log_event(project_root: Path, event: str, role: str = "", **detail: object) -> None:
    path = events_path(project_root)
    line = json.dumps(build_event(event, role, detail))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def read_events(project_root: Path) -> list[dict[str, object]]:
    path = events_path(project_root)
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]
