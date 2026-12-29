import json
import subprocess
from io import StringIO
from pathlib import Path

import pytest
from factory.events import read_events
from factory.hook import role_end, role_start, session_start

PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "factory"
TICKET = ".factory/tickets/story-a.md"


def git(root: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", *identity, *args], cwd=root, check=True, capture_output=True)


def put(root: Path, path: str, text: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(root))
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(PLUGIN_ROOT))
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    git(root, "init")
    put(root, ".gitignore", ".factory/\n")
    put(root, "src/app.py", "old\n")
    put(root, "tests/test_app.py", "old\n")
    put(root, TICKET, "---\nstatus: ready\n---\n")
    git(root, "add", ".")
    git(root, "commit", "-m", "start")
    return root


def hook_data(role: str, again: bool = False) -> StringIO:
    data = {"agent_type": f"factory:{role}", "agent_id": "a1", "stop_hook_active": again}
    return StringIO(json.dumps(data))


def start(role: str) -> str:
    output = StringIO()
    role_start(hook_data(role), output)
    return output.getvalue()


def end(role: str, again: bool = False) -> tuple[int, str]:
    errors = StringIO()
    code = role_end(hook_data(role, again), errors)
    return code, errors.getvalue()


@pytest.mark.parametrize(
    ("role", "path", "text", "code"),
    [
        ("tester", "src/app.py", "new\n", 2),
        ("tester", "tests/test_app.py", "new\n", 0),
        ("reviewer", "src/app.py", "new\n", 2),
        ("improver", "src/app.py", "new\n", 2),
        ("improver", ".factory/lessons/builder.md", "Reuse first.\n", 0),
        ("builder", "src/app.py", "new\n", 0),
        ("builder", "tests/test_app.py", "new\n", 2),
        ("builder", TICKET, "changed\n", 2),
        ("planner", TICKET, "---\nstatus: backlog\n---\n", 0),
        ("planner", TICKET, "---\nstatus: done\n---\n", 2),
        ("syncer", TICKET, "---\nstatus: built\n---\n", 2),
    ],
)
def test_change_is_checked_when_the_role_ends(
    repo: Path, role: str, path: str, text: str, code: int
) -> None:
    start(role)
    put(repo, path, text)
    assert end(role)[0] == code


@pytest.mark.parametrize("table", ["{bad", '{"roles": {"builder": {}}}'])
def test_role_cannot_weaken_its_own_end_check(repo: Path, table: str) -> None:
    start("builder")
    put(repo, ".factory/roles.json", table)
    code, message = end("builder")
    assert code == 2
    assert "role table" in message


def test_committed_breach_is_found(repo: Path) -> None:
    start("builder")
    put(repo, "tests/test_app.py", "weaker\n")
    git(repo, "commit", "-am", "hide it")
    code, message = end("builder")
    assert code == 2
    assert "tests/test_app.py" in message


def test_earlier_user_edits_are_not_blamed_on_the_role(repo: Path) -> None:
    put(repo, "tests/test_app.py", "user edit\n")
    start("builder")
    git(repo, "commit", "-am", "commit the user edit as it is")
    assert end("builder")[0] == 0


def test_undo_clears_the_breach(repo: Path) -> None:
    start("builder")
    put(repo, "tests/test_app.py", "weaker\n")
    assert end("builder")[0] == 2
    put(repo, "tests/test_app.py", "old\n")
    assert end("builder", again=True)[0] == 0
    assert [e["event"] for e in read_events(repo)] == ["role_start", "wall_breach", "role_end"]


def test_open_breach_is_logged_and_does_not_loop(repo: Path) -> None:
    start("builder")
    (repo / "tests/test_app.py").unlink()
    assert end("builder")[0] == 2
    assert end("builder", again=True)[0] == 0
    assert "wall_breach_open" in [e["event"] for e in read_events(repo)]


def test_session_gets_the_router_only_in_a_factory_project(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = StringIO()
    session_start(StringIO("{}"), output)
    detail = json.loads(output.getvalue())["hookSpecificOutput"]
    assert detail["hookEventName"] == "SessionStart"
    assert "factory:live" in detail["additionalContext"]

    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    other = StringIO()
    session_start(StringIO("{}"), other)
    assert other.getvalue() == ""


def test_role_gets_its_own_lessons_at_start(repo: Path) -> None:
    put(repo, ".factory/lessons/builder.md", "Reuse the date helper.\n")
    context = json.loads(start("builder"))["hookSpecificOutput"]["additionalContext"]
    assert "Reuse the date helper." in context
    assert start("tester") == ""


def test_role_gets_its_own_skills_and_its_lessons_at_start(repo: Path) -> None:
    put(repo, ".factory/config.json", '{"skills": {"builder": ["ui-build", "shadcn"]}}')
    put(repo, ".factory/lessons/builder.md", "Reuse the date helper.\n")
    context = json.loads(start("builder"))["hookSpecificOutput"]["additionalContext"]
    assert "- ui-build\n- shadcn" in context
    assert "Reuse the date helper." in context
    assert start("tester") == ""


@pytest.mark.parametrize(
    "config", ["{bad", "[1]", '{"skills": ["x"]}', '{"skills": {"builder": "ui-build"}}']
)
def test_broken_skills_map_is_reported_and_keeps_the_lessons(repo: Path, config: str) -> None:
    put(repo, ".factory/config.json", config)
    put(repo, ".factory/lessons/builder.md", "Reuse the date helper.\n")
    context = json.loads(start("builder"))["hookSpecificOutput"]["additionalContext"]
    assert "skills map in .factory/config.json does not load" in context
    assert "Reuse the date helper." in context
