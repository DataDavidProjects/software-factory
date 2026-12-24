import json
from pathlib import Path

import pytest
from factory.cli import main
from factory.events import log_event, read_events
from factory.retro import trigger_reason
from factory.rules import Call, decide
from factory.table import Table, load_table
from factory.tokens import summarize

PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "factory"


def table_with_remote(tmp_path: Path) -> Table:
    folder = tmp_path / ".factory"
    folder.mkdir()
    extra = {"patterns": {"remote": "db push|--linked"}, "everyone": {"command_deny": ["remote"]}}
    (folder / "roles.json").write_text(json.dumps(extra))
    return load_table(PLUGIN_ROOT, tmp_path)


def call(role: str, tool: str, path: str = "", command: str = "") -> Call:
    return Call(f"factory:{role}", tool, path, command)


@pytest.mark.parametrize(
    ("role", "tool", "path", "blocked"),
    [
        ("proposer", "Write", "/r/.factory/retros/e1/proposals.json", False),
        ("proposer", "Write", "/r/.factory/retros/e1/retro.md", True),
        ("retro", "Write", "/r/.factory/retros/e1/findings.json", False),
        ("retro", "Write", "/r/.factory/retros/e1/proposals.json", True),
        ("improver", "Edit", "/r/.claude/agents/slice-builder.md", False),
        ("improver", "Edit", "/r/.factory/roles.json", True),
        ("improver", "Edit", "/r/.claude/hooks/guard.sh", True),
        ("improver", "Edit", "/r/src/app.py", True),
        ("ux", "Write", "/r/openspec/changes/x/slices/1/ux.md", False),
        ("ux", "Write", "/r/src/app.py", True),
        ("planner", "Write", "/r/.factory/tickets/epic-a/story-b.md", False),
        ("planner", "Write", "/r/.factory/docs/prd.md", False),
        ("builder", "Write", "/r/.factory/tickets/epic-a/story-b.md", True),
        ("tester", "Write", "/r/.factory/tickets/epic-a/story-b.md", True),
    ],
)
def test_new_roles(tmp_path: Path, role: str, tool: str, path: str, blocked: bool) -> None:
    table = table_with_remote(tmp_path)
    assert decide(table, call(role, tool, path)).blocked is blocked


@pytest.mark.parametrize(
    ("role", "command", "blocked"),
    [
        ("builder", "supabase db push", True),
        ("tester", "ls --linked", True),
        ("builder", "ls tests && echo x > out.txt", False),
        ("builder", "echo x > tests/a.py && ls", True),
        ("builder", "pytest tests/ 2>&1 | tail -3", False),
        ("builder", "pytest > /dev/null", False),
        ("retro", "git log --stat", False),
    ],
)
def test_shell_segments_and_project_denies(
    tmp_path: Path, role: str, command: str, blocked: bool
) -> None:
    table = table_with_remote(tmp_path)
    assert decide(table, call(role, "Bash", command=command)).blocked is blocked


def test_tokens_count_each_message_once() -> None:
    usage = {"input_tokens": 10, "output_tokens": 5}
    message = {"id": "m1", "model": "haiku", "usage": usage}
    entries: list[dict[str, object]] = [
        {"message": message, "timestamp": "2026-01-01T00:00:00Z"},
        {"message": message, "timestamp": "2026-01-01T00:00:02Z"},
    ]
    result = summarize(entries)
    assert result["processed_tokens"] == 15
    assert result["output_tokens"] == 5
    assert result["wall_ms"] == 2000
    assert result["model"] == "haiku"


def write_events(root: Path, rows: list[tuple[str, str]]) -> None:
    for name, ticket in rows:
        detail = {"ticket": ticket} if ticket else {}
        log_event(root, name, "", **detail)


START = ("slice_start", "t1")
FAIL = ("review_fail", "")
WALL = ("wall_block", "")


@pytest.mark.parametrize(
    ("rows", "reason"),
    [
        ([START, FAIL, FAIL], ""),
        ([START, FAIL, FAIL, FAIL], "3 FAIL rounds"),
        ([START, WALL, WALL], "2 wall blocks"),
        ([WALL, WALL, START, WALL], ""),
        ([("slice_start", "t2"), WALL, WALL], ""),
        ([START, ("slice_start", "t2"), WALL, WALL], ""),
        ([START, WALL, WALL, ("retro_done", "t1")], ""),
        ([START, WALL, WALL, ("retro_done", "t1"), WALL, WALL], "2 wall blocks"),
        ([START, ("wall_breach_open", "")], "1 open breaches"),
    ],
)
def test_retro_trigger_counts_only_the_open_window_of_the_ticket(
    tmp_path: Path, rows: list[tuple[str, str]], reason: str
) -> None:
    write_events(tmp_path, rows)
    assert trigger_reason(read_events(tmp_path), "t1") == reason


def test_event_cli_logs_the_ticket_id(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    main(["event", "slice_start", "lead", "--ticket", "story-login"])
    last = read_events(tmp_path)[-1]
    assert last["detail"] == {"ticket": "story-login"}
