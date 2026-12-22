import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
from contextlib import suppress
from pathlib import Path

from factory.config import Config

CONTROL_SUFFIX = ".noop.patch"
HINT_LINE = re.compile(r"^#\s*tests:\s*(.+?)\s*$", re.MULTILINE)
TIMEOUT_SECONDS = 600
Row = dict[str, object]


def git(cwd: Path, args: list[str]) -> str:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    done = subprocess.run(
        ["git", *args], cwd=cwd, env=env, text=True, check=True, capture_output=True
    )
    return done.stdout.strip()


def split_patch(text: str) -> tuple[str, str]:
    start = text.find("diff --git")
    return ("", text) if start == -1 else (text[:start], text[start:])


def body_hash(text: str) -> str:
    return hashlib.sha256(split_patch(text)[1].encode("utf-8")).hexdigest()


def hints_of(text: str) -> list[str]:
    header = split_patch(text)[0]
    files = [name for line in HINT_LINE.findall(header) for name in line.split()]
    return list(dict.fromkeys(files))


def is_control(name: str) -> bool:
    return name.endswith(CONTROL_SUFFIX)


def ordered(names: list[str]) -> list[str]:
    plain = sorted(name for name in names if not is_control(name))
    controls = sorted(name for name in names if is_control(name))
    return [*plain, *controls]


def group_patches(patch_dir: Path) -> list[list[str]]:
    names = [path.name for path in patch_dir.iterdir() if path.name.endswith(".patch")]
    groups: dict[str, list[str]] = {}
    for name in ordered(names):
        digest = body_hash((patch_dir / name).read_text(encoding="utf-8"))
        groups.setdefault(digest, []).append(name)
    return list(groups.values())


def run_shell(command: str, cwd: Path) -> tuple[bool, str]:
    if not command:
        return False, ""
    child = subprocess.Popen(
        ["sh", "-c", command],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        output, _ = child.communicate(timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        with suppress(ProcessLookupError):
            os.killpg(child.pid, signal.SIGTERM)
        output, _ = child.communicate()
        return True, output
    return child.returncode != 0, output


def attempt(worktree: Path, config: Config, test: str) -> bool:
    reset_red, _ = run_shell(config.reset_command, worktree)
    if reset_red:
        return True
    red, _ = run_shell(test, worktree)
    return red


def targeted_test(config: Config, hints: list[str], names: list[str]) -> str:
    has_control = any(is_control(name) for name in names)
    if not config.targeted_command or not hints or has_control:
        return ""
    files = " ".join(shlex.quote(hint) for hint in hints)
    return config.targeted_command.replace("{files}", files)


def run_mutant(worktree: Path, config: Config, hints: list[str], names: list[str]) -> bool:
    targeted = targeted_test(config, hints, names)
    if targeted and attempt(worktree, config, targeted):
        return True
    return attempt(worktree, config, config.test_command)


def apply_patch(worktree: Path, patch: Path) -> bool:
    try:
        git(worktree, ["apply", str(patch)])
    except subprocess.CalledProcessError:
        return False
    return True


def restore(worktree: Path) -> None:
    git(worktree, ["reset", "--hard", "-q"])
    git(worktree, ["clean", "-fdq"])


def problem_for(applied: bool, control: bool, red: bool) -> str:
    if not applied:
        return "patch does not apply"
    if control and red:
        return "control patch turned a test red"
    if not control and not red:
        return "mutant survived, no test went red"
    return ""


def rows_for(names: list[str], applied: bool, red: bool) -> list[Row]:
    rows: list[Row] = []
    for name in names:
        control = is_control(name)
        problem = problem_for(applied, control, red)
        rows.append(
            {
                "patch": name,
                "reviewer": name.split("-")[0],
                "control": control,
                "applied": applied,
                "red": red,
                "problem": problem,
            }
        )
    return rows


def run_group(worktree: Path, patch_dir: Path, config: Config, names: list[str]) -> list[Row]:
    first = patch_dir / names[0]
    if not apply_patch(worktree, first.resolve()):
        return rows_for(names, False, False)
    hints = hints_of(first.read_text(encoding="utf-8"))
    red = run_mutant(worktree, config, hints, names)
    restore(worktree)
    return rows_for(names, True, red)


def control_state(rows: list[Row]) -> str:
    controls = [row for row in rows if row["control"]]
    if not controls:
        return "missing"
    return "red" if any(row["problem"] for row in controls) else "green"


def summarize(rows: list[Row]) -> dict[str, object]:
    plain = [row for row in rows if not row["control"]]
    return {
        "patches": len(rows),
        "killed": sum(1 for row in plain if row["applied"] and row["red"]),
        "survived": sum(1 for row in plain if row["applied"] and not row["red"]),
        "unapplied": sum(1 for row in plain if not row["applied"]),
        "control": control_state(rows),
    }


def exit_code(rows: list[Row], summary: dict[str, object]) -> int:
    has_problem = any(row["problem"] for row in rows)
    return 1 if has_problem or summary["control"] == "missing" else 0


def run_batch(project_root: Path, patch_dir: Path, config: Config) -> int:
    worktree = project_root / ".claude" / "worktrees" / f"mutation-batch-{os.getpid()}"
    worktree.parent.mkdir(parents=True, exist_ok=True)
    git(project_root, ["worktree", "add", "--detach", str(worktree), config.base_ref])
    try:
        rows = [
            row
            for names in group_patches(patch_dir)
            for row in run_group(worktree, patch_dir, config, names)
        ]
    finally:
        git(project_root, ["worktree", "remove", "--force", str(worktree)])
    summary = summarize(rows)
    report = json.dumps({"summary": summary, "rows": rows}, indent=2)
    (patch_dir / "report.json").write_text(report + "\n", encoding="utf-8")
    print(json.dumps(summary))
    return exit_code(rows, summary)
