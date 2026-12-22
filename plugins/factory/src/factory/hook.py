import json
import os
import sys
from pathlib import Path
from typing import TextIO

from factory.events import log_event
from factory.rules import Call, decide
from factory.table import TableError, load_table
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


def guard(stream: TextIO, errors: TextIO) -> int:
    try:
        data = dict(json.load(stream))
        root = project_root(data)
        call = call_from(data)
        decision = decide(load_table(plugin_root(), root), call)
    except (ValueError, TableError, OSError):
        return 0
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


def track(stream: TextIO, event: str) -> int:
    try:
        data = dict(json.load(stream))
        log_event(
            project_root(data),
            event,
            str(data.get("agent_type") or ""),
            session=data.get("session_id"),
        )
    except (ValueError, OSError):
        return 0
    return 0


def transcript_path(data: dict[str, object]) -> Path | None:
    text = data.get("agent_transcript_path") or data.get("transcript_path")
    return Path(str(text)).expanduser() if text else None


def role_end(stream: TextIO) -> int:
    try:
        data = dict(json.load(stream))
        path = transcript_path(data)
        usage = summarize(read_entries(path)) if path and path.is_file() else {}
        role = str(data.get("agent_type") or "")
        log_event(project_root(data), "role_end", role, agent=data.get("agent_id"), **usage)
    except (ValueError, OSError):
        return 0
    return 0


def run(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "guard":
        return guard(sys.stdin, sys.stderr)
    if command == "role-end":
        return role_end(sys.stdin)
    if command == "track":
        return track(sys.stdin, argv[1])
    return 0
