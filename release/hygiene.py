import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

HOME_PATH = re.compile(r"(/Users/|/home/)(?!<)[A-Za-z0-9._-]+/")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TOKEN = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bap]-[A-Za-z0-9-]{10,})"
)

ALLOWED_EMAILS = {"noreply@anthropic.com"}
SKIPPED_FILES = {"uv.lock"}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str


LineRule = Callable[[str], bool]


def has_home_path(line: str) -> bool:
    return HOME_PATH.search(line) is not None


def has_email(line: str) -> bool:
    found = (match.group(0) for match in EMAIL.finditer(line))
    return any(address not in ALLOWED_EMAILS for address in found)


def has_token(line: str) -> bool:
    return TOKEN.search(line) is not None


LINE_RULES: dict[str, LineRule] = {
    "home path": has_home_path,
    "email address": has_email,
    "token pattern": has_token,
}


def is_run_record(path: str) -> bool:
    return path.startswith(".factory/runs/") or "/.factory/runs/" in path


def read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []


def line_findings(relative: str, lines: list[str]) -> list[Finding]:
    found: list[Finding] = []
    for number, line in enumerate(lines, start=1):
        found.extend(
            Finding(relative, number, rule) for rule, test in LINE_RULES.items() if test(line)
        )
    return found


def scan_file(root: Path, relative: str) -> list[Finding]:
    if is_run_record(relative):
        return [Finding(relative, 0, "run record")]
    if Path(relative).name in SKIPPED_FILES:
        return []
    return line_findings(relative, read_lines(root / relative))


def tracked_files(root: Path) -> list[str]:
    done = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True)
    return [name for name in done.stdout.splitlines() if (root / name).is_file()]


def scan_repository(root: Path) -> list[Finding]:
    found: list[Finding] = []
    for relative in tracked_files(root):
        found.extend(scan_file(root, relative))
    return found


def describe(findings: list[Finding]) -> str:
    return "\n".join(f"{f.path}:{f.line}: {f.rule}" for f in findings)
