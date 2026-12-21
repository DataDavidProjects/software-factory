import re
from collections.abc import Callable
from dataclasses import dataclass

from factory.table import Role, Table

WRITE_TOOLS = frozenset({"Write", "Edit", "NotebookEdit"})
READ_TOOLS = frozenset({"Read", "Grep", "Glob"})
SHELL_WRITE = re.compile(
    r"(>[^&]|(^|[\s;&|])(tee|mv|cp|rm|sed\s+-i|git\s+(add|commit|push|checkout|reset))\s)"
)


@dataclass(frozen=True)
class Call:
    role: str
    tool: str
    path: str
    command: str


@dataclass(frozen=True)
class Decision:
    blocked: bool
    reason: str = ""


def matches_any(text: str, patterns: tuple[re.Pattern[str], ...]) -> bool:
    return any(pattern.search(text) for pattern in patterns)


def role_names(call_role: str) -> str:
    return call_role.split(":")[-1]


def write_reason(role: Role, path: str) -> str:
    if matches_any(path, role.write_deny):
        return "the role may not write this path"
    if role.write_allow and not matches_any(path, role.write_allow):
        return "the role may write only its own paths"
    return ""


def read_reason(role: Role, path: str) -> str:
    return "the role may not read this path" if matches_any(path, role.read_deny) else ""


def shell_read_reason(role: Role, command: str) -> str:
    return (
        "the command names a path the role may not read"
        if matches_any(command, role.read_deny)
        else ""
    )


def shell_write_reason(role: Role, command: str) -> str:
    if not SHELL_WRITE.search(command):
        return ""
    if not role.shell_writes:
        return "the role may not change files through the shell"
    if matches_any(command, role.write_deny):
        return "the command writes a path the role may not write"
    return ""


SHELL_RULES: tuple[Callable[[Role, str], str], ...] = (shell_read_reason, shell_write_reason)


def first_reason(reasons: list[str]) -> str:
    return next((reason for reason in reasons if reason), "")


def reason_for(role: Role, call: Call) -> str:
    if call.tool in WRITE_TOOLS:
        return write_reason(role, call.path)
    if call.tool in READ_TOOLS:
        return read_reason(role, call.path)
    if call.tool == "Bash":
        return first_reason([rule(role, call.command) for rule in SHELL_RULES])
    return ""


def decide(table: Table, call: Call) -> Decision:
    name = role_names(call.role)
    role = table.roles.get(name)
    if role is None:
        return Decision(False)
    reasons = [reason_for(table.everyone, call), reason_for(role, call)]
    reason = first_reason(reasons)
    return Decision(bool(reason), reason)
