from pathlib import Path

from factory_cli.compat import schema_note, version_check
from factory_cli.project import ProjectPaths
from factory_cli.project_config import ConfigError, load_project_config
from factory_cli.version import installed_version


def session_notes(root: Path) -> list[str]:
    if not ProjectPaths(root).factory_yaml.exists():
        return []
    try:
        config = load_project_config(root)
    except ConfigError as error:
        return [f"factory: {error}"]
    notes = [schema_note(config)]
    result = version_check(config, installed_version())
    notes.append(None if result.ok else result.message)
    return [f"factory: {note}" for note in notes if note]
