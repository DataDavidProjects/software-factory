import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from factory_cli.paths import plugin_root

PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")
BUILT_IN = frozenset({"skill"})


class PromptError(Exception):
    pass


@dataclass(frozen=True)
class PromptSpec:
    stage: str
    skill: str
    placeholders: tuple[str, ...]
    template: str


def prompt_path(stage: str, root: Path | None = None) -> Path:
    return (root or plugin_root()) / "prompts" / f"{stage}.yaml"


def used_names(template: str) -> set[str]:
    return set(PLACEHOLDER.findall(template)) - BUILT_IN


def declared_matches_template(spec: PromptSpec) -> str | None:
    undeclared = used_names(spec.template) - set(spec.placeholders)
    unused = set(spec.placeholders) - used_names(spec.template)
    if undeclared or unused:
        return f"prompt {spec.stage}: undeclared {sorted(undeclared)}, unused {sorted(unused)}"
    return None


def load_prompt(stage: str, root: Path | None = None) -> PromptSpec:
    path = prompt_path(stage, root)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise PromptError(f"cannot read prompt {path}: {error}") from error
    spec = PromptSpec(
        str(data["stage"]), str(data["skill"]), tuple(data["placeholders"]), str(data["template"])
    )
    mismatch = declared_matches_template(spec)
    if mismatch:
        raise PromptError(mismatch)
    return spec


def check_values(spec: PromptSpec, values: dict[str, str]) -> None:
    missing = set(spec.placeholders) - set(values)
    unknown = set(values) - set(spec.placeholders)
    if missing or unknown:
        raise PromptError(
            f"prompt {spec.stage}: missing {sorted(missing)}, unknown {sorted(unknown)}"
        )


def render(spec: PromptSpec, values: dict[str, str]) -> str:
    check_values(spec, values)
    lookup = {**values, "skill": spec.skill}
    return PLACEHOLDER.sub(lambda match: lookup[match.group(1)], spec.template)
