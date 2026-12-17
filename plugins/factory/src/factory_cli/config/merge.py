from typing import Any

ADDITIVE_KEYS = frozenset({"skills", "context"})


def merge_list(base: list[Any], extra: list[Any], additive: bool) -> list[Any]:
    if not additive:
        return list(extra)
    return list(dict.fromkeys([*base, *extra]))


def merge_value(key: str, base: Any, override: Any) -> Any:
    if isinstance(base, dict) and isinstance(override, dict):
        return deep_merge(base, override)
    if isinstance(base, list) and isinstance(override, list):
        return merge_list(base, override, key in ADDITIVE_KEYS)
    return override


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        merged[key] = merge_value(key, base.get(key), value) if key in base else value
    return merged
