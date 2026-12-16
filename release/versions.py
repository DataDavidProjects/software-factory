import json
import re
from dataclasses import dataclass
from pathlib import Path

CHANGELOG_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.MULTILINE)
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
TAG_PREFIX = "factory--v"


class VersionError(Exception):
    pass


@dataclass(frozen=True)
class VersionSources:
    json_fields: list[tuple[str, str]]
    changelog: str


def load_sources(root: Path) -> VersionSources:
    data = json.loads((root / "release" / "versions.json").read_text(encoding="utf-8"))
    fields = [(entry["file"], entry["key"]) for entry in data["json_fields"]]
    return VersionSources(fields, data["changelog"])


def read_json_field(root: Path, file: str, key: str) -> str:
    return str(json.loads((root / file).read_text(encoding="utf-8"))[key])


def changelog_version(root: Path, changelog: str) -> str | None:
    path = root / changelog
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    match = CHANGELOG_HEADING.search(text)
    return match.group(1) if match else None


def collect_versions(root: Path) -> dict[str, str | None]:
    sources = load_sources(root)
    versions: dict[str, str | None] = {
        f"{file}:{key}": read_json_field(root, file, key) for file, key in sources.json_fields
    }
    versions[sources.changelog] = changelog_version(root, sources.changelog)
    return versions


def drift_problems(root: Path) -> list[str]:
    versions = collect_versions(root)
    distinct = {value for value in versions.values()}
    if len(distinct) == 1 and None not in distinct:
        return []
    return [f"{name} = {value}" for name, value in versions.items()]


def write_json_field(root: Path, file: str, key: str, version: str) -> None:
    path = root / file
    data = json.loads(path.read_text(encoding="utf-8"))
    data[key] = version
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def set_version(root: Path, version: str) -> None:
    if not SEMVER.match(version):
        raise VersionError(f"not a semantic version: {version}")
    for file, key in load_sources(root).json_fields:
        write_json_field(root, file, key, version)


def tag_name(version: str) -> str:
    return f"{TAG_PREFIX}{version}"
