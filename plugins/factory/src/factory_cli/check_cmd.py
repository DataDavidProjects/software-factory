from pathlib import Path

from factory_cli.compat import schema_note
from factory_cli.project_config import load_project_config


def run_check(root: Path) -> str:
    config = load_project_config(root)
    note = schema_note(config)
    return note or f"ok: schema {config.schema_version}, accepted {config.accepted_versions}"
