from dataclasses import dataclass

from factory_cli.project_config import ProjectConfig
from factory_cli.version_range import RangeError, in_range

PLUGIN_SCHEMA_VERSION = 2


@dataclass(frozen=True)
class Compatibility:
    ok: bool
    message: str


def version_check(config: ProjectConfig, installed: str) -> Compatibility:
    try:
        accepted = in_range(installed, config.accepted_versions)
    except RangeError as error:
        return Compatibility(False, f"factory.yaml accepted_versions is invalid: {error}")
    message = f"installed factory {installed}, project requires {config.accepted_versions}"
    return Compatibility(accepted, message)


def schema_note(config: ProjectConfig) -> str | None:
    if config.schema_version == PLUGIN_SCHEMA_VERSION:
        return None
    if config.schema_version < PLUGIN_SCHEMA_VERSION:
        return (
            f"project schema {config.schema_version} is older than plugin schema "
            f"{PLUGIN_SCHEMA_VERSION}: run `factory upgrade`"
        )
    return (
        f"project schema {config.schema_version} is newer than plugin schema "
        f"{PLUGIN_SCHEMA_VERSION}: install a newer factory or restore factory.yaml"
    )
