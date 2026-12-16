from dataclasses import dataclass
from pathlib import Path

MARKETPLACE_NAME = "factory-market"
PLUGIN_ID = f"factory@{MARKETPLACE_NAME}"


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def factory_yaml(self) -> Path:
        return self.root / "factory.yaml"

    @property
    def factory_dir(self) -> Path:
        return self.root / ".factory"

    @property
    def keep_file(self) -> Path:
        return self.factory_dir / ".gitkeep"

    @property
    def agents_md(self) -> Path:
        return self.root / "AGENTS.md"

    @property
    def settings(self) -> Path:
        return self.root / ".claude" / "settings.json"


def install_command() -> str:
    return f"claude plugin install {PLUGIN_ID} --scope project"


def reminder_command() -> str:
    return (
        "command -v factory >/dev/null 2>&1 || "
        f"echo 'factory plugin not installed: run {install_command()}'"
    )
