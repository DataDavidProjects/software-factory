import re
from collections.abc import Callable
from dataclasses import dataclass

from factory.table import Role, Table

WRITE_TOOLS = frozenset({"Write", "Edit", "NotebookEdit"})
READ_TOOLS = frozenset({"Read", "Grep", "Glob"})
WRITE_COMMAND = re.compile(
    r"(^|\s)(tee|mv|cp|rm|sed\s+-i|git\s+(add|commit|push|checkout|reset))(\s|$)"
)
REDIRECT_TARGET = re.compile(r">+\s*([^\s>]+)")
QUOTES = str.maketrans({"'": " ", '"': " "})
CLOSED_STATUS = re.compile(r"^status:\s*(built|done)\s*$", re.MULTILINE)
ROLE_TABLE_PATH = re.compile(r"(^|/)\.factory/roles\.json$")
TICKET_PATH = re.compile(r"(^|/)\.factory/tickets/.*\.md$")
HARMLESS_REDIRECT = re.compile(r"\d*>\s*/dev/null|\d*>&\d")
SEGMENT_SPLIT = re.compile(r"[;&|]+")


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


def segments_of(command: str) -> list[str]:
    cleaned = HARMLESS_REDIRECT.sub(" ", command).translate(QUOTES)
    return [part.strip() for part in SEGMENT_SPLIT.split(cleaned) if part.strip()]


def shell_read_reason(role: Role, command: str) -> str:
    if matches_any(command, role.read_deny):
        return "the command names a path the role may not read"
    return ""


def shell_deny_reason(role: Role, command: str) -> str:
    if matches_any(command, role.command_deny):
        return "the command is not allowed for any role"
    return ""


def written_text(segment: str) -> str:
    if WRITE_COMMAND.search(segment):
        return segment
    return " ".join(REDIRECT_TARGET.findall(segment))


def segment_write_reason(role: Role, segment: str) -> str:
    written = written_text(segment)
    if not written:
        return ""
    if not role.shell_writes:
        return "the role may not change files through the shell"
    if matches_any(written, role.write_deny):
        return "the command writes a path the role may not write"
    return ""


def shell_write_reason(role: Role, command: str) -> str:
    reasons = [segment_write_reason(role, segment) for segment in segments_of(command)]
    return first_reason(reasons)


SHELL_RULES: tuple[Callable[[Role, str], str], ...] = (
    shell_deny_reason,
    shell_read_reason,
    shell_write_reason,
)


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
    role = table.roles.get(role_names(call.role))
    if role is None:
        return Decision(False)
    reason = first_reason([reason_for(table.everyone, call), reason_for(role, call)])
    return Decision(bool(reason), reason)


def status_reason(path: str, text: str) -> str:
    if TICKET_PATH.search(path) and CLOSED_STATUS.search(text):
        return "only the lead sets a ticket to built or done"
    return ""


def role_table_reason(path: str) -> str:
    # Fixed in code: a role that edits the table could otherwise remove this rule.
    return "no role may change the role table" if ROLE_TABLE_PATH.search(path) else ""


def change_reason(table: Table, call_role: str, path: str, text: str) -> str:
    role = table.roles.get(role_names(call_role))
    if role is None:
        return ""
    limits = [write_reason(table.everyone, path), write_reason(role, path)]
    return first_reason([role_table_reason(path), *limits, status_reason(path, text)])
