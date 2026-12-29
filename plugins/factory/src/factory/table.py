import json
import re
from dataclasses import dataclass
from pathlib import Path

RULE_KEYS = ("write_allow", "write_deny", "read_deny", "command_deny")


class TableError(ValueError):
    pass


@dataclass(frozen=True)
class Role:
    write_allow: tuple[re.Pattern[str], ...] = ()
    write_deny: tuple[re.Pattern[str], ...] = ()
    read_deny: tuple[re.Pattern[str], ...] = ()
    command_deny: tuple[re.Pattern[str], ...] = ()
    shell_writes: bool = True


@dataclass(frozen=True)
class Table:
    roles: dict[str, Role]
    everyone: Role


def read_json(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return dict(json.loads(path.read_text(encoding="utf-8")))


def as_map(value: object) -> dict[str, object]:
    return dict(value) if isinstance(value, dict) else {}


def merge_group(base: dict[str, object], extra: dict[str, object], key: str) -> dict[str, object]:
    return {**as_map(base.get(key)), **as_map(extra.get(key))}


def merge_everyone(base: dict[str, object], extra: dict[str, object]) -> dict[str, list[object]]:
    keys = {*as_map(base.get("everyone")), *as_map(extra.get("everyone"))}
    first = as_map(base.get("everyone"))
    second = as_map(extra.get("everyone"))
    return {key: [*list(first.get(key, [])), *list(second.get(key, []))] for key in keys}  # type: ignore[call-overload]


def merge_tables(base: dict[str, object], extra: dict[str, object]) -> dict[str, object]:
    return {
        "patterns": merge_group(base, extra, "patterns"),
        "roles": merge_group(base, extra, "roles"),
        "everyone": merge_everyone(base, extra),
    }


def compile_names(
    names: list[str], patterns: dict[str, re.Pattern[str]]
) -> tuple[re.Pattern[str], ...]:
    unknown = [name for name in names if name not in patterns]
    if unknown:
        raise TableError(f"unknown pattern: {', '.join(unknown)}")
    return tuple(patterns[name] for name in names)


def build_role(spec: dict[str, object], patterns: dict[str, re.Pattern[str]]) -> Role:
    unknown = set(spec) - set(RULE_KEYS) - {"shell_writes"}
    if unknown:
        raise TableError(f"unknown field: {', '.join(sorted(unknown))}")
    lists = {key: compile_names(list(spec.get(key, [])), patterns) for key in RULE_KEYS}  # type: ignore[call-overload]
    return Role(shell_writes=bool(spec.get("shell_writes", True)), **lists)


def build_table(raw: dict[str, object]) -> Table:
    pattern_text = dict(raw.get("patterns", {}))  # type: ignore[call-overload]
    patterns = {name: re.compile(text) for name, text in pattern_text.items()}
    role_specs = dict(raw.get("roles", {}))  # type: ignore[call-overload]
    roles = {name: build_role(spec, patterns) for name, spec in role_specs.items()}
    everyone = build_role(dict(raw.get("everyone", {})), patterns)  # type: ignore[call-overload]
    return Table(roles=roles, everyone=everyone)


def merged_tables(plugin_root: Path, project_root: Path) -> dict[str, object]:
    base = read_json(plugin_root / "roles.json")
    extra = read_json(project_root / ".factory" / "roles.json")
    return merge_tables(base, extra)


def load_table(plugin_root: Path, project_root: Path) -> Table:
    return build_table(merged_tables(plugin_root, project_root))


def load_pattern(plugin_root: Path, project_root: Path, name: str) -> re.Pattern[str]:
    patterns = as_map(merged_tables(plugin_root, project_root)["patterns"])
    return re.compile(str(patterns[name]))
