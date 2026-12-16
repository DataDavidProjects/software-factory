from pathlib import Path


def plugin_root() -> Path:
    package_dir = Path(__file__).resolve().parent
    return package_dir.parent.parent


def manifest_path(root: Path) -> Path:
    return root / ".claude-plugin" / "plugin.json"
