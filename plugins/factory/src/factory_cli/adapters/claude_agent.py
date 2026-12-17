from dataclasses import dataclass
from pathlib import Path

import yaml

from factory_cli.paths import plugin_root


class UnknownAlias(Exception):
    pass


@dataclass(frozen=True)
class ClaudeAgent:
    aliases: dict[str, str]
    efforts: tuple[str, ...]
    name: str = "claude"

    def known_aliases(self) -> tuple[str, ...]:
        return tuple(self.aliases)

    def resolve_model(self, alias: str) -> str:
        model_id = self.aliases.get(alias)
        if model_id is None:
            raise UnknownAlias(f"unknown model alias {alias!r}")
        return model_id


def models_path() -> Path:
    return plugin_root() / "config" / "claude_models.yaml"


def load_claude_agent(path: Path | None = None) -> ClaudeAgent:
    data = yaml.safe_load((path or models_path()).read_text(encoding="utf-8"))
    return ClaudeAgent(dict(data["aliases"]), tuple(data["efforts"]))
