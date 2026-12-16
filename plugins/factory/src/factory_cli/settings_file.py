import json
from pathlib import Path
from typing import Any

from factory_cli.marketplace import MarketSource
from factory_cli.project import MARKETPLACE_NAME, PLUGIN_ID, reminder_command


class SettingsError(Exception):
    pass


def read_settings(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return load_object(path)


def load_object(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise SettingsError(f"cannot read {path}: {error}") from error
    return data if isinstance(data, dict) else {}


def with_registration(settings: dict[str, Any], source: MarketSource) -> dict[str, Any]:
    merged = dict(settings)
    markets = dict(merged.get("extraKnownMarketplaces", {}))
    markets[MARKETPLACE_NAME] = {"source": source}
    plugins = dict(merged.get("enabledPlugins", {}))
    plugins[PLUGIN_ID] = True
    merged["extraKnownMarketplaces"] = markets
    merged["enabledPlugins"] = plugins
    merged["hooks"] = with_reminder_hook(dict(merged.get("hooks", {})))
    return merged


def reminder_entry() -> dict[str, Any]:
    return {"hooks": [{"type": "command", "command": reminder_command()}]}


def with_reminder_hook(hooks: dict[str, Any]) -> dict[str, Any]:
    entries = list(hooks.get("SessionStart", []))
    entries.append(reminder_entry())
    hooks["SessionStart"] = entries
    return hooks


def is_registered(settings: dict[str, Any]) -> bool:
    markets = settings.get("extraKnownMarketplaces", {})
    return MARKETPLACE_NAME in markets


def write_settings(path: Path, settings: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
