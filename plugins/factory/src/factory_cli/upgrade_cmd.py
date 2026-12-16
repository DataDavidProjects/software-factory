from collections.abc import Callable
from pathlib import Path

from factory_cli.compat import PLUGIN_SCHEMA_VERSION
from factory_cli.migrations import Migration, pending_migrations
from factory_cli.project import ProjectPaths
from factory_cli.project_config import load_project_config

Confirm = Callable[[str], bool]


def describe_plan(pending: list[Migration]) -> str:
    lines = [f"- {migration.description}" for migration in pending]
    return "migrations to apply:\n" + "\n".join(lines)


def apply_all(paths: ProjectPaths, pending: list[Migration]) -> None:
    for migration in pending:
        migration.apply(paths)


def run_upgrade(root: Path, confirm: Confirm) -> str:
    config = load_project_config(root)
    pending = pending_migrations(config.schema_version, PLUGIN_SCHEMA_VERSION)
    if not pending:
        return "nothing to upgrade: the project matches the installed factory"
    plan = describe_plan(pending)
    if not confirm(plan):
        return f"{plan}\ndeclined: no file was changed"
    apply_all(ProjectPaths(root), pending)
    return f"{plan}\napplied: schema is now {PLUGIN_SCHEMA_VERSION}"
