import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path

from release.changelog import (
    commit_subjects,
    group_subjects,
    last_tag,
    prepend_section,
    render_section,
)
from release.steps import ReleaseCheck, code_checks, eval_check
from release.versions import (
    VersionError,
    changelog_version,
    collect_versions,
    load_sources,
    set_version,
    tag_name,
)

ROOT = Path(__file__).resolve().parent.parent
EVAL_THRESHOLD = 1.0
EVAL_MAX_COST_USD = 1.0


def run_checks(checks: list[ReleaseCheck]) -> list[str]:
    failures: list[str] = []
    for check in checks:
        problem = check.run()
        print(f"{'ok  ' if problem is None else 'FAIL'} {check.name}")
        if problem:
            failures.append(f"{check.name}:\n{problem}")
    return failures


def release_checks(root: Path, with_evals: bool) -> list[ReleaseCheck]:
    checks = code_checks(root)
    if with_evals:
        checks.append(eval_check(root, EVAL_THRESHOLD, EVAL_MAX_COST_USD))
    return checks


def report_failures(failures: list[str]) -> None:
    if failures:
        print("\n\n".join(failures), file=sys.stderr)


def command_check(root: Path, with_evals: bool) -> int:
    failures = run_checks(release_checks(root, with_evals))
    report_failures(failures)
    return 1 if failures else 0


def command_bump(root: Path, version: str) -> int:
    set_version(root, version)
    subjects = commit_subjects(root, last_tag(root))
    section = render_section(version, group_subjects(subjects), date.today())
    prepend_section(root, load_sources(root).changelog, section)
    print(f"bumped to {version}; review CHANGELOG.md and commit")
    return 0


def create_tag(root: Path, name: str) -> None:
    subprocess.run(["git", "tag", name], cwd=root, check=True)


def command_tag(root: Path, checks: list[ReleaseCheck]) -> int:
    failures = run_checks(checks)
    if failures:
        print("no tag created", file=sys.stderr)
        report_failures(failures)
        return 1
    version = changelog_version(root, load_sources(root).changelog) or ""
    create_tag(root, tag_name(version))
    print(f"created tag {tag_name(version)} (not pushed)")
    return 0


def usage() -> int:
    print("usage: release check [--with-evals] | bump X.Y.Z | tag | versions", file=sys.stderr)
    return 2


def handle_check(args: list[str]) -> int:
    return command_check(ROOT, "--with-evals" in args)


def handle_bump(args: list[str]) -> int:
    return command_bump(ROOT, args[0]) if len(args) == 1 else usage()


def handle_tag(_: list[str]) -> int:
    return command_tag(ROOT, release_checks(ROOT, with_evals=True))


def handle_versions(_: list[str]) -> int:
    print(collect_versions(ROOT))
    return 0


HANDLERS: dict[str, Callable[[list[str]], int]] = {
    "check": handle_check,
    "bump": handle_bump,
    "tag": handle_tag,
    "versions": handle_versions,
}


def main(argv: list[str]) -> int:
    handler = HANDLERS.get(argv[0] if argv else "")
    if handler is None:
        return usage()
    try:
        return handler(argv[1:])
    except VersionError as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
