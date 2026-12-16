import json
from pathlib import Path

from factory_cli.paths import manifest_path, plugin_root


class ManifestError(Exception):
    pass


def read_manifest(root: Path) -> dict[str, object]:
    path = manifest_path(root)
    try:
        text = path.read_text(encoding="utf-8")
        return dict(json.loads(text))
    except (OSError, ValueError) as error:
        raise ManifestError(f"cannot read {path}: {error}") from error


def installed_version(root: Path | None = None) -> str:
    manifest = read_manifest(root or plugin_root())
    return str(manifest.get("version", ""))
