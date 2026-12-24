import json
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

HOOK_FILES = frozenset({".factory/events.jsonl"})


@dataclass(frozen=True)
class Snapshot:
    head: str
    files: dict[str, str]


def git(root: Path, *args: str, stdin: str | None = None) -> str:
    done = subprocess.run(
        ["git", *args], cwd=root, input=stdin, capture_output=True, text=True, check=False
    )
    return done.stdout if done.returncode == 0 else ""


def work_root(project_root: Path) -> Path:
    top = git(project_root, "rev-parse", "--show-toplevel").strip()
    return Path(top) if top else project_root.resolve()


def dirty_paths(root: Path) -> set[str]:
    listing = git(root, "status", "--porcelain", "-z", "-uall", "--no-renames")
    return {row[3:] for row in listing.split("\0") if row}


def factory_paths(root: Path, project_root: Path) -> set[str]:
    folder = project_root.resolve() / ".factory"
    return {str(path.relative_to(root)) for path in folder.rglob("*") if path.is_file()}


def watched_paths(root: Path, project_root: Path) -> set[str]:
    # .factory is often in .gitignore, so git status alone does not list it.
    return dirty_paths(root) | factory_paths(root, project_root)


def is_hook_file(path: str) -> bool:
    return any(path.endswith(name) for name in HOOK_FILES)


def hash_files(root: Path, paths: set[str]) -> dict[str, str]:
    present = sorted(path for path in paths if (root / path).is_file())
    if not present:
        return {}
    hashes = git(root, "hash-object", "--stdin-paths", stdin="\n".join(present) + "\n")
    return dict(zip(present, hashes.splitlines(), strict=False))


def take_snapshot(project_root: Path) -> Snapshot:
    root = work_root(project_root)
    paths = watched_paths(root, project_root)
    current = hash_files(root, paths)
    # An empty hash marks a file that was already deleted.
    files = {path: current.get(path, "") for path in paths}
    return Snapshot(git(root, "rev-parse", "--verify", "-q", "HEAD").strip(), files)


def committed_since(root: Path, head: str) -> set[str]:
    if not head:
        return set()
    listing = git(root, "diff", "--name-only", "-z", "--no-renames", head, "HEAD")
    return {path for path in listing.split("\0") if path}


def hash_before(root: Path, before: Snapshot, path: str) -> str:
    if path in before.files:
        return before.files[path]
    return git(root, "rev-parse", "--verify", "-q", f"{before.head}:{path}").strip()


def changed_since(project_root: Path, before: Snapshot) -> list[str]:
    root = work_root(project_root)
    committed = committed_since(root, before.head)
    paths = {*before.files, *watched_paths(root, project_root), *committed}
    after = hash_files(root, paths)
    changed = [path for path in paths if after.get(path, "") != hash_before(root, before, path)]
    return sorted(path for path in changed if not is_hook_file(path))


def snapshot_path(agent_id: str) -> Path:
    return Path(tempfile.gettempdir()) / "factory-snapshots" / f"{Path(agent_id).name}.json"


def save_snapshot(agent_id: str, snapshot: Snapshot) -> None:
    path = snapshot_path(agent_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(snapshot)), encoding="utf-8")


def load_snapshot(agent_id: str) -> Snapshot | None:
    path = snapshot_path(agent_id)
    if not agent_id or not path.is_file():
        return None
    return Snapshot(**json.loads(path.read_text(encoding="utf-8")))


def drop_snapshot(agent_id: str) -> None:
    snapshot_path(agent_id).unlink(missing_ok=True)
