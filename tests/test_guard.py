import json
from io import StringIO
from pathlib import Path

import pytest
from factory.events import read_events
from factory.hook import guard
from factory.rules import Call, decide
from factory.table import Table, TableError, build_table, load_table

PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "factory"


@pytest.fixture
def table() -> Table:
    return load_table(PLUGIN_ROOT, PLUGIN_ROOT / "no-project")


def call(role: str, tool: str, path: str = "", command: str = "") -> Call:
    return Call(role=f"factory:{role}", tool=tool, path=path, command=command)


@pytest.mark.parametrize(
    ("role", "tool", "path", "blocked"),
    [
        ("builder", "Edit", "/r/tests/test_a.py", True),
        ("builder", "Edit", "/r/src/a.py", False),
        ("builder", "Write", "/r/openspec/changes/x/specs/a.md", True),
        ("tester", "Write", "/r/src/a.py", True),
        ("tester", "Write", "/r/tests/test_a.py", False),
        ("tester", "Read", "/r/openspec/changes/x/design.md", True),
        ("planner", "Write", "/r/tests/test_a.py", True),
        ("planner", "Write", "/r/openspec/changes/x/slices/1/brief.md", False),
        ("reviewer", "Read", "/r/openspec/changes/x/slices/1/verdicts/1/review-a.json", True),
        ("reviewer", "Write", "/r/src/a.py", True),
        ("reviewer", "Write", "/r/.claude/worktrees/review-a/src/a.py", False),
        ("retro", "Write", "/r/src/a.py", True),
        ("retro", "Write", "/r/openspec/changes/x/slices/1/retro.md", False),
        ("builder", "Read", "/r/.env.local", True),
    ],
)
def test_file_tools(table: Table, role: str, tool: str, path: str, blocked: bool) -> None:
    assert decide(table, call(role, tool, path)).blocked is blocked


@pytest.mark.parametrize(
    ("role", "command", "blocked"),
    [
        ("builder", "sed -i 's/a/b/' tests/test_a.py", True),
        ("builder", "echo x > tests/test_a.py", True),
        ("builder", "uv run pytest tests/", False),
        ("tester", "cat openspec/changes/x/design.md", True),
        ("retro", "git commit -m x", True),
        ("retro", "echo x > notes.txt", True),
        ("retro", "git log --stat", False),
        ("reviewer", "cat slices/1/verdicts/1/review-b.json", True),
    ],
)
def test_shell(table: Table, role: str, command: str, blocked: bool) -> None:
    assert decide(table, call(role, "Bash", command=command)).blocked is blocked


def test_main_session_and_foreign_agents_are_never_blocked(table: Table) -> None:
    for role in ("", "other:helper"):
        assert not decide(table, Call(role, "Write", "/r/tests/a.py", "")).blocked


def test_unknown_pattern_name_is_refused() -> None:
    raw = {"patterns": {"a": "x"}, "roles": {"r": {"write_deny": ["missing"]}}}
    with pytest.raises(TableError, match="unknown pattern"):
        build_table(raw)


def test_unknown_field_is_refused() -> None:
    with pytest.raises(TableError, match="unknown field"):
        build_table({"patterns": {}, "roles": {"r": {"colour": []}}})


def hook_input(root: Path, role: str, path: str) -> StringIO:
    data = {
        "cwd": str(root),
        "agent_type": role,
        "tool_name": "Edit",
        "tool_input": {"file_path": path},
    }
    return StringIO(json.dumps(data))


def test_block_exits_2_and_logs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(PLUGIN_ROOT))
    errors = StringIO()
    code = guard(hook_input(tmp_path, "factory:builder", "/r/tests/test_a.py"), errors)
    assert code == 2
    assert "may not write" in errors.getvalue()
    assert read_events(tmp_path)[0]["event"] == "wall_block"


def test_unreadable_input_never_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(PLUGIN_ROOT))
    assert guard(StringIO("not json"), StringIO()) == 0


def test_project_table_overrides_a_role(tmp_path: Path) -> None:
    folder = tmp_path / ".factory"
    folder.mkdir()
    (folder / "roles.json").write_text(json.dumps({"roles": {"builder": {"write_deny": ["env"]}}}))
    merged = load_table(PLUGIN_ROOT, tmp_path)
    assert not decide(merged, call("builder", "Edit", "/r/tests/test_a.py")).blocked
