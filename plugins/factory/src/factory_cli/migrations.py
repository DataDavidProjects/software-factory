import re
from collections.abc import Callable
from dataclasses import dataclass

from factory_cli.project import ProjectPaths

SCHEMA_LINE = re.compile(r"^schema_version:\s*\d+\s*$", re.MULTILINE)
RUNNER_BLOCK = "runner:\n  default: subagents\n"


@dataclass(frozen=True)
class Migration:
    from_schema: int
    description: str
    apply: Callable[[ProjectPaths], None]


def with_schema_version(text: str, version: int) -> str:
    return SCHEMA_LINE.sub(f"schema_version: {version}", text, count=1)


def with_runner_block(text: str) -> str:
    has_runner = re.search(r"^runner:", text, re.MULTILINE) is not None
    if has_runner:
        return text
    separator = "" if text.endswith("\n") else "\n"
    return text + separator + RUNNER_BLOCK


def migrate_1_to_2(paths: ProjectPaths) -> None:
    text = paths.factory_yaml.read_text(encoding="utf-8")
    updated = with_schema_version(with_runner_block(text), 2)
    paths.factory_yaml.write_text(updated, encoding="utf-8")


MIGRATIONS: list[Migration] = [
    Migration(1, "add `runner.default: subagents` to factory.yaml (schema 1 -> 2)", migrate_1_to_2),
]


def is_pending(migration: Migration, project_schema: int, plugin_schema: int) -> bool:
    return project_schema <= migration.from_schema < plugin_schema


def pending_migrations(project_schema: int, plugin_schema: int) -> list[Migration]:
    ordered = sorted(MIGRATIONS, key=lambda migration: migration.from_schema)
    return [m for m in ordered if is_pending(m, project_schema, plugin_schema)]
