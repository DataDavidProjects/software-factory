from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from factory_cli.project import ProjectPaths


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class ProjectConfig:
    schema_version: int
    accepted_versions: str


def load_mapping(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise ConfigError(f"cannot read {path}: {error}") from error
    return data if isinstance(data, dict) else {}


def required_text(data: dict[str, Any], section: str, key: str) -> str:
    value = (data.get(section) or {}).get(key)
    if not isinstance(value, str) or not value:
        raise ConfigError(f"factory.yaml needs {section}.{key}")
    return value


def required_schema(data: dict[str, Any]) -> int:
    value = data.get("schema_version")
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ConfigError("factory.yaml needs schema_version as a positive integer")
    return value


def load_project_config(root: Path) -> ProjectConfig:
    path = ProjectPaths(root).factory_yaml
    if not path.exists():
        raise ConfigError(f"{path} not found: run `factory init`")
    data = load_mapping(path)
    return ProjectConfig(
        schema_version=required_schema(data),
        accepted_versions=required_text(data, "factory", "accepted_versions"),
    )
