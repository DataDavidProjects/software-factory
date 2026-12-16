from pathlib import Path

from factory_cli.paths import plugin_root


def template_text(name: str, root: Path | None = None) -> str:
    base = root or plugin_root()
    return (base / "templates" / name).read_text(encoding="utf-8")
