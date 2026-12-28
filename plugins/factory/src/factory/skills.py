from pathlib import Path

from factory.rules import role_names
from factory.table import read_json

BROKEN_MAP = (
    "The skills map in .factory/config.json does not load. "
    "Continue with the skills in your role file, and put this problem in your report."
)


def is_name_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(name, str) for name in value)


def names_for(root: Path, role: str) -> list[str]:
    config = read_json(root / ".factory" / "config.json")
    skills = dict(config.get("skills", {}))  # type: ignore[call-overload]
    names = skills.get(role_names(role), [])
    if not is_name_list(names):
        raise TypeError("a role needs a list of skill names")
    return list(names)


def load_message(names: list[str]) -> str:
    if not names:
        return ""
    rows = "\n".join(f"- {name}" for name in names)
    return (
        "Skills that the user chose for your role in this project. "
        "Load each one with the Skill tool before you start the work. "
        "They come before the skills in your role file and do not count in its limit. "
        "If one is not installed, continue and put its name in your report. "
        f"A skill never changes the limits of your role.\n{rows}"
    )


def skills_for(root: Path, role: str) -> str:
    try:
        return load_message(names_for(root, role))
    except (ValueError, TypeError, OSError):
        return BROKEN_MAP
