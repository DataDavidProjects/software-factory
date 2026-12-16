import operator
from collections.abc import Callable

Version = tuple[int, int, int]
Comparison = Callable[[Version, Version], bool]

OPERATORS: dict[str, Comparison] = {
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq,
    ">": operator.gt,
    "<": operator.lt,
}


class RangeError(Exception):
    pass


def parse_version(text: str) -> Version:
    parts = text.strip().split(".")
    try:
        major, minor, patch = (int(part) for part in parts)
    except ValueError as error:
        raise RangeError(f"not a version: {text!r}") from error
    return major, minor, patch


def split_clause(clause: str) -> tuple[str, str]:
    stripped = clause.strip()
    for symbol in OPERATORS:
        if stripped.startswith(symbol):
            return symbol, stripped[len(symbol) :]
    raise RangeError(f"clause needs an operator: {clause!r}")


def clause_holds(clause: str, version: Version) -> bool:
    symbol, bound_text = split_clause(clause)
    compare = OPERATORS[symbol]
    return compare(version, parse_version(bound_text))


def in_range(version_text: str, spec: str) -> bool:
    version = parse_version(version_text)
    clauses = spec.split(",")
    return all(clause_holds(clause, version) for clause in clauses)
