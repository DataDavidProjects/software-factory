import json
import os
import re
import sys
from pathlib import Path
from typing import TextIO

from factory.changes import (
    changed_since,
    drop_snapshot,
    load_snapshot,
    save_snapshot,
    take_snapshot,
    work_root,
)
from factory.events import log_event
from factory.rules import Call, Decision, change_reason, decide, role_names
from factory.skills import skills_for
from factory.table import Table, load_table
from factory.tokens import read_entries, summarize


def project_root(data: dict[str, object]) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(data.get("cwd") or "."))


def plugin_root() -> Path:
    return Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parents[2])


def call_from(data: dict[str, object]) -> Call:
    tool_input = dict(data.get("tool_input") or {})  # type: ignore[call-overload]
    path = str(tool_input.get("file_path") or tool_input.get("path") or "")
    command = str(tool_input.get("command") or "")
    role = str(data.get("agent_type") or "")
    return Call(role=role, tool=str(data.get("tool_name") or ""), path=path, command=command)


def is_factory_role(role: str) -> bool:
    return role.startswith("factory:")


def broken_table(role: str, error: Exception) -> Decision:
    # A table that does not load must not turn the walls off.
    reason = f"the role table does not load ({error}). Stop and tell the user"
    return Decision(is_factory_role(role), reason)


def decision_for(root: Path, call: Call) -> Decision:
    try:
        return decide(load_table(plugin_root(), root), call)
    except (ValueError, TypeError, re.error, OSError) as error:
        return broken_table(call.role, error)


def read_input(stream: TextIO) -> dict[str, object] | None:
    try:
        return dict(json.load(stream))
    except (ValueError, TypeError):
        return None


def guard(stream: TextIO, errors: TextIO) -> int:
    data = read_input(stream)
    if data is None:
        return 0
    root = project_root(data)
    call = call_from(data)
    decision = decision_for(root, call)
    if not decision.blocked:
        return 0
    record_block(root, call, decision.reason)
    errors.write(f"Blocked for role '{call.role}': {decision.reason}\n")
    return 2


def record_block(root: Path, call: Call, reason: str) -> None:
    try:
        log_event(
            root,
            "wall_block",
            call.role,
            tool=call.tool,
            path=(call.path or call.command)[:200],
            reason=reason,
        )
    except OSError:
        return


def lessons_for(root: Path, role: str) -> str:
    path = root / ".factory" / "lessons" / f"{role_names(role)}.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return f"Lessons from earlier work in this project. Follow them.\n\n{text}" if text else ""


def context_for(root: Path, role: str) -> str:
    parts = [skills_for(root, role), lessons_for(root, role)]
    return "\n\n".join(part for part in parts if part)


def context_output(event: str, context: str) -> str:
    detail = {"hookEventName": event, "additionalContext": context}
    return json.dumps({"hookSpecificOutput": detail})


def start_role(data: dict[str, object], output: TextIO) -> None:
    root = project_root(data)
    role = str(data.get("agent_type") or "")
    log_event(root, "role_start", role, session=data.get("session_id"))
    if not is_factory_role(role):
        return
    save_snapshot(str(data.get("agent_id") or ""), take_snapshot(root))
    context = context_for(root, role)
    if context:
        output.write(context_output("SubagentStart", context))


def role_start(stream: TextIO, output: TextIO) -> int:
    try:
        start_role(dict(json.load(stream)), output)
    except (ValueError, OSError):
        return 0
    return 0


def session_start(stream: TextIO, output: TextIO) -> int:
    root = project_root(read_input(stream) or {})
    if (root / ".factory").is_dir():
        router = (plugin_root() / "router.md").read_text(encoding="utf-8")
        output.write(context_output("SessionStart", router))
    return 0


def transcript_path(data: dict[str, object]) -> Path | None:
    text = data.get("agent_transcript_path") or data.get("transcript_path")
    return Path(str(text)).expanduser() if text else None


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def table_at_end(root: Path) -> Table:
    try:
        return load_table(plugin_root(), root)
    except (ValueError, TypeError, re.error):
        return load_table(plugin_root(), plugin_root())


def find_breaches(root: Path, role: str, agent_id: str) -> list[str]:
    before = load_snapshot(agent_id)
    if before is None:
        return []
    table = table_at_end(root)
    top = work_root(root)
    changed = changed_since(root, before)
    reasons = [
        (path, change_reason(table, role, f"/{path}", text_of(top / path))) for path in changed
    ]
    return [f"{path}: {reason}" for path, reason in reasons if reason]


def breach_message(breaches: list[str]) -> str:
    rows = "\n".join(f"- {breach}" for breach in breaches)
    return (
        f"These changes are outside the limits of your role:\n{rows}\n"
        "Undo each one that you made, and only those. If you did not make a change, "
        "or you cannot undo it, leave it and list it in your report under BREACH. "
        "Do not restore a file from git if it had uncommitted edits before you started: "
        "that deletes the work of the user. List it under BREACH.\n"
    )


def log_role_end(root: Path, role: str, data: dict[str, object]) -> None:
    path = transcript_path(data)
    usage = summarize(read_entries(path)) if path and path.is_file() else {}
    log_event(root, "role_end", role, agent=data.get("agent_id"), **usage)


def end_role(data: dict[str, object], errors: TextIO) -> int:
    root = project_root(data)
    role = str(data.get("agent_type") or "")
    agent_id = str(data.get("agent_id") or "")
    breaches = find_breaches(root, role, agent_id)
    second_try = bool(data.get("stop_hook_active"))
    if breaches:
        event = "wall_breach_open" if second_try else "wall_breach"
        log_event(root, event, role, reason="; ".join(breaches)[:1000])
    if breaches and not second_try:
        errors.write(breach_message(breaches))
        return 2
    drop_snapshot(agent_id)
    log_role_end(root, role, data)
    return 0


def role_end(stream: TextIO, errors: TextIO) -> int:
    try:
        return end_role(dict(json.load(stream)), errors)
    except (ValueError, OSError):
        return 0


def run(argv: list[str]) -> int:
    match argv[:1]:
        case ["guard"]:
            return guard(sys.stdin, sys.stderr)
        case ["role-start"]:
            return role_start(sys.stdin, sys.stdout)
        case ["session-start"]:
            return session_start(sys.stdin, sys.stdout)
        case ["role-end"]:
            return role_end(sys.stdin, sys.stderr)
        case _:
            return 0
