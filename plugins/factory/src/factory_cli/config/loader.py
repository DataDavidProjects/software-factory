from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from factory_cli.config.merge import deep_merge
from factory_cli.config.models import STAGE_NAMES, FactoryConfig
from factory_cli.paths import plugin_root


class ConfigLoadError(Exception):
    pass


def defaults_path() -> Path:
    return plugin_root() / "config" / "defaults.yaml"


def read_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise ConfigLoadError(f"cannot read {path}: {error}") from error
    return data if isinstance(data, dict) else {}


def format_error(error: Any) -> str:
    location = ".".join(str(part) for part in error["loc"])
    kind = error["type"]
    if kind == "extra_forbidden":
        return f"unknown key {location}"
    return f"{location}: {error['msg']}"


def validation_message(error: ValidationError) -> str:
    return "; ".join(format_error(item) for item in error.errors())


def unknown_stage_names(raw: dict[str, Any]) -> list[str]:
    stages = raw.get("stages", {})
    return [name for name in stages if name not in STAGE_NAMES]


def reject_unknown_stages(raw: dict[str, Any]) -> None:
    unknown = unknown_stage_names(raw)
    if unknown:
        raise ConfigLoadError(f"unknown stage {', '.join(unknown)}")


def build_config(merged: dict[str, Any]) -> FactoryConfig:
    try:
        return FactoryConfig.model_validate(merged)
    except ValidationError as error:
        raise ConfigLoadError(validation_message(error)) from error


def project_overrides(project_file: Path | None) -> dict[str, Any]:
    return read_yaml(project_file) if project_file and project_file.exists() else {}


def load_config(project_file: Path | None) -> FactoryConfig:
    overrides = project_overrides(project_file)
    reject_unknown_stages(overrides)
    merged = deep_merge(read_yaml(defaults_path()), overrides)
    return build_config(merged)
