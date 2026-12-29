import json
import re
from dataclasses import dataclass
from pathlib import Path

from factory.changes import dirty_paths, git, work_root
from factory.hook import plugin_root
from factory.table import load_pattern, read_json

CODE_ONLY = ("--", ".", ":(exclude).factory", ":(exclude)openspec")
NO_SYNC_POINT = "no sync point: the project has no tickets in git and no .factory/sync.json"


@dataclass(frozen=True)
class Drift:
    since: str
    commits: list[str]
    files: list[str]
    uncommitted: list[str]


def marker_path(root: Path) -> Path:
    return root / ".factory" / "sync.json"


def head_of(root: Path) -> str:
    return git(root, "rev-parse", "--verify", "-q", "HEAD").strip()


def marked_commit(root: Path) -> str:
    commit = str(read_json(marker_path(root)).get("commit") or "")
    # A rewritten history can drop the marked commit.
    is_in_history = bool(commit) and git(root, "merge-base", commit, "HEAD").strip() == commit
    return commit if is_in_history else ""


def first_ticket_commit(root: Path) -> str:
    log = git(root, "log", "--diff-filter=A", "--format=%H", "--", ".factory/tickets")
    return log.split()[-1] if log.strip() else ""


def sync_point(root: Path) -> str:
    return marked_commit(root) or first_ticket_commit(root)


def is_code(path: str) -> bool:
    folders = Path(path).parts[:-1]
    return ".factory" not in folders and "openspec" not in folders


def find_drift(root: Path, since: str) -> Drift:
    span = f"{since}..HEAD"
    commits = git(root, "log", "--no-merges", "--format=%h %s", span, *CODE_ONLY)
    names = git(root, "log", "--no-merges", "--format=", "--name-only", span, *CODE_ONLY)
    uncommitted = [path for path in dirty_paths(work_root(root)) if is_code(path)]
    return Drift(since, commits.splitlines(), sorted(set(names.split("\n")) - {""}), uncommitted)


def section(title: str, rows: list[str]) -> str:
    body = [f"  {row}" for row in rows] or ["  none"]
    return "\n".join([f"{title}: {len(rows)}", *body])


def risky_files(drift: Drift, risky: re.Pattern[str]) -> list[str]:
    return sorted(path for path in {*drift.files, *drift.uncommitted} if risky.search(path))


def drift_text(drift: Drift, risky: re.Pattern[str]) -> str:
    parts = [
        f"since {drift.since[:7]}",
        section("commits", drift.commits),
        section("files", drift.files),
        section("uncommitted", sorted(drift.uncommitted)),
        section("risky (by name)", risky_files(drift, risky)),
    ]
    return "\n".join(parts)


def report(root: Path) -> str:
    since = sync_point(root)
    if not since:
        return NO_SYNC_POINT
    drift = find_drift(root, since)
    if not (drift.commits or drift.uncommitted):
        return "no drift"
    return drift_text(drift, load_pattern(plugin_root(), root, "risky"))


def mark_synced(root: Path) -> str:
    commit = head_of(root)
    if not commit:
        return "not marked: the project has no commit"
    path = marker_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"commit": commit}) + "\n", encoding="utf-8")
    return f"synced at {commit[:7]}"
