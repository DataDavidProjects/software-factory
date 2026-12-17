import subprocess
from pathlib import Path


class GitError(Exception):
    pass


class GitCli:
    def __init__(self, project_root: Path) -> None:
        self.root = project_root

    def git(self, *args: str, cwd: Path | None = None) -> str:
        done = subprocess.run(
            ["git", *args], cwd=cwd or self.root, capture_output=True, text=True, check=False
        )
        if done.returncode != 0:
            raise GitError(f"git {' '.join(args)}: {done.stderr.strip()}")
        return done.stdout.strip()

    def absolute(self, path: str) -> Path:
        target = Path(path)
        return target if target.is_absolute() else self.root / target

    def current_branch(self) -> str:
        return self.git("rev-parse", "--abbrev-ref", "HEAD")

    def create_worktree(self, path: str, branch: str, base: str) -> None:
        self.git("worktree", "add", "-q", "-b", branch, path, base)

    def remove_worktree(self, path: str, branch: str) -> None:
        self.git("worktree", "remove", "--force", path)
        self.git("branch", "-D", branch)

    def changed_files(self, worktree: str, base: str) -> tuple[str, ...]:
        committed = self.git("diff", "--name-only", f"{base}...HEAD", cwd=self.absolute(worktree))
        pending = self.git(
            "status", "--porcelain", "--untracked-files=all", cwd=self.absolute(worktree)
        )
        names = set(committed.splitlines()) | {line[3:] for line in pending.splitlines()}
        return tuple(sorted(name for name in names if name))

    def branch_changed_files(self, branch: str, base: str) -> tuple[str, ...]:
        out = self.git("diff", "--name-only", f"{base}...{branch}")
        return tuple(sorted(line for line in out.splitlines() if line))

    def commit_all(self, worktree: str, message: str) -> None:
        self.git("add", "-A", cwd=self.absolute(worktree))
        self.git(
            "-c",
            "user.name=factory",
            "-c",
            "user.email=factory@localhost",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            message,
            cwd=self.absolute(worktree),
        )
