import re
import shutil
from pathlib import Path

from factory_cli.paths import plugin_root

PATH_IN_BACKTICKS = re.compile(r"`([^`]+)`")
SECTION_COPIES = {"_shared": "_shared", "references": "references", "stages": "_stages"}


def icm_source(root: Path | None = None) -> Path:
    return (root or plugin_root()) / "icm"


def copy_tree(source: Path, target: Path) -> bool:
    changed = False
    for file in sorted(path for path in source.rglob("*") if path.is_file()):
        destination = target / file.relative_to(source)
        changed = copy_missing(file, destination) or changed
    return changed


def copy_missing(file: Path, destination: Path) -> bool:
    if destination.exists():
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(file, destination)
    return True


def install_icm(factory_dir: Path, root: Path | None = None) -> bool:
    source = icm_source(root)
    results = [
        copy_tree(source / name, factory_dir / target) for name, target in SECTION_COPIES.items()
    ]
    return any(results)


def reference_section(text: str) -> str:
    start = text.find("### Reference")
    end = text.find("### Working")
    return text[start:end] if start != -1 and end != -1 else ""


def reference_paths(context_text: str) -> list[str]:
    return PATH_IN_BACKTICKS.findall(reference_section(context_text))


def broken_references(factory_dir: Path) -> list[str]:
    broken: list[str] = []
    for context in sorted((factory_dir / "_stages").glob("*/CONTEXT.md")):
        paths = reference_paths(context.read_text(encoding="utf-8"))
        broken.extend(
            f"{context.parent.name}: {p}" for p in paths if not (factory_dir / p).exists()
        )
    return broken
