import json
import re
from dataclasses import dataclass
from pathlib import Path

RULE_KEYS = ("write_allow", "write_deny", "read_deny")


class TableError(ValueError):
    pass


@dataclass(frozen=True)
class Role:
    write_allow: tuple[re.Pattern[str], ...] = ()
    write_deny: tuple[re.Pattern[str], ...] = ()
    read_deny: tuple[re.Pattern[str], ...] = ()
    shell_writes: bool = True


@dataclass(frozen=True)
class Table:
    roles: dict[str, Role]
    everyone: Role


def read_json(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return dict(json.loads(path.read_text(encoding="utf-8")))


def merge_tables(base: dict[str, object], extra: dict[str, object]) -> dict[str, object]:
    merged = dict(base)
    for key in ("patterns", "roles"):
        merged[key] = {**dict(base.get(key, {})), **dict(extra.get(key, {}))}  # type: ignore[call-overload]
    merged["everyone"] = extra.get("everyone", base.get("everyone", {}))
    return merged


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


def load_table(plugin_root: Path, project_root: Path) -> Table:
    base = read_json(plugin_root / "roles.json")
    extra = read_json(project_root / ".factory" / "roles.json")
    return build_table(merge_tables(base, extra))
