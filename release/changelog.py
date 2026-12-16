import re
import subprocess
from datetime import date
from pathlib import Path

SUBJECT = re.compile(r"^(?P<type>[a-z]+)(\([^)]*\))?(?P<bang>!)?: (?P<text>.+)$")
SECTIONS = {"feat": "Features", "fix": "Fixes", "perf": "Performance", "docs": "Documentation"}
HEADER = "# Changelog\n\n"


def last_tag(root: Path) -> str | None:
    done = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0", "--match", "factory--v*"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return done.stdout.strip() or None


def commit_subjects(root: Path, since: str | None) -> list[str]:
    span = f"{since}..HEAD" if since else "HEAD"
    done = subprocess.run(
        ["git", "log", span, "--format=%s"], cwd=root, capture_output=True, text=True, check=True
    )
    return done.stdout.splitlines()


def group_subjects(subjects: list[str]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for subject in subjects:
        match = SUBJECT.match(subject)
        title = SECTIONS.get(match.group("type")) if match else None
        if match and title:
            grouped.setdefault(title, []).append(match.group("text"))
    return grouped


def render_section(version: str, grouped: dict[str, list[str]], today: date) -> str:
    lines = [f"## [{version}] - {today.isoformat()}", ""]
    for title, items in grouped.items():
        lines.append(f"### {title}")
        lines.extend(f"- {item}" for item in items)
        lines.append("")
    return "\n".join(lines) + "\n"


def prepend_section(root: Path, changelog: str, section: str) -> None:
    path = root / changelog
    existing = path.read_text(encoding="utf-8") if path.exists() else HEADER
    body = existing.removeprefix(HEADER)
    path.write_text(HEADER + section + body, encoding="utf-8")
