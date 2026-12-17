from dataclasses import dataclass, field
from pathlib import Path

from factory_cli.application.icm import install_icm
from factory_cli.marketplace import parse_source
from factory_cli.project import ProjectPaths, install_command
from factory_cli.settings_file import (
    is_registered,
    read_settings,
    with_registration,
    write_settings,
)
from factory_cli.templates import template_text


@dataclass
class InitReport:
    changed: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)

    def record(self, name: str, was_changed: bool) -> None:
        target = self.changed if was_changed else self.unchanged
        target.append(name)


def write_factory_yaml(paths: ProjectPaths) -> bool:
    if paths.factory_yaml.exists():
        return False
    paths.factory_yaml.write_text(template_text("factory.yaml"), encoding="utf-8")
    return True


def write_factory_dir(paths: ProjectPaths) -> bool:
    if paths.keep_file.exists():
        return False
    paths.factory_dir.mkdir(exist_ok=True)
    paths.keep_file.write_text("", encoding="utf-8")
    return True


def write_icm(paths: ProjectPaths) -> bool:
    return install_icm(paths.factory_dir)


IGNORED_PATHS = (".claude/worktrees/", ".factory/worktrees/")


def gitignore_lines(paths: ProjectPaths) -> list[str]:
    target = paths.root / ".gitignore"
    return target.read_text(encoding="utf-8").splitlines() if target.exists() else []


def write_gitignore(paths: ProjectPaths) -> bool:
    existing = gitignore_lines(paths)
    missing = [entry for entry in IGNORED_PATHS if entry not in existing]
    if not missing:
        return False
    (paths.root / ".gitignore").write_text(
        "\n".join([*existing, *missing]) + "\n", encoding="utf-8"
    )
    return True


def agents_text(paths: ProjectPaths) -> str:
    return paths.agents_md.read_text(encoding="utf-8") if paths.agents_md.exists() else ""


def write_agents_line(paths: ProjectPaths) -> bool:
    line = template_text("agents_line.txt").strip()
    current = agents_text(paths)
    if line in current:
        return False
    separator = "" if current.endswith("\n") or not current else "\n"
    paths.agents_md.write_text(f"{current}{separator}{line}\n", encoding="utf-8")
    return True


def write_registration(paths: ProjectPaths, source_text: str) -> bool:
    current = read_settings(paths.settings)
    if is_registered(current):
        return False
    merged = with_registration(current, parse_source(source_text))
    write_settings(paths.settings, merged)
    return True


def run_init(root: Path, source_text: str) -> InitReport:
    paths = ProjectPaths(root)
    report = InitReport()
    report.record("factory.yaml", write_factory_yaml(paths))
    report.record(".factory/", write_factory_dir(paths))
    report.record("stage contracts", write_icm(paths))
    report.record(".gitignore", write_gitignore(paths))
    report.record("AGENTS.md", write_agents_line(paths))
    report.record(".claude/settings.json", write_registration(paths, source_text))
    return report


def describe(report: InitReport) -> str:
    changed = ", ".join(report.changed) or "nothing"
    unchanged = ", ".join(report.unchanged) or "nothing"
    return f"changed: {changed}\nalready present: {unchanged}\nnext: {install_command()}"
