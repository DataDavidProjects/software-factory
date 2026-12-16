import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from release.hygiene import describe, scan_repository
from release.versions import drift_problems

Problem = str | None


@dataclass(frozen=True)
class ReleaseCheck:
    name: str
    run: Callable[[], Problem]


def command_check(name: str, argv: list[str], root: Path) -> ReleaseCheck:
    def run() -> Problem:
        done = subprocess.run(argv, cwd=root, capture_output=True, text=True, check=False)
        tail = (done.stdout + done.stderr).strip().splitlines()[-8:]
        return None if done.returncode == 0 else "\n".join(tail)

    return ReleaseCheck(name, run)


def drift_check(root: Path) -> ReleaseCheck:
    def run() -> Problem:
        problems = drift_problems(root)
        return "\n".join(problems) if problems else None

    return ReleaseCheck("version drift", run)


def hygiene_check(root: Path) -> ReleaseCheck:
    def run() -> Problem:
        findings = scan_repository(root)
        return describe(findings) if findings else None

    return ReleaseCheck("repository hygiene", run)


def code_checks(root: Path) -> list[ReleaseCheck]:
    plugin = "plugins/factory"
    return [
        command_check(
            "plugin validate", ["claude", "plugin", "validate", plugin, "--strict"], root
        ),
        command_check(
            "marketplace validate", ["claude", "plugin", "validate", ".", "--strict"], root
        ),
        command_check("lint", ["uv", "run", "ruff", "check"], root),
        command_check("type check", ["uv", "run", "mypy"], root),
        command_check("tests", ["uv", "run", "pytest", "-q"], root),
        command_check("openspec", ["openspec", "validate", "--all", "--strict"], root),
        drift_check(root),
        hygiene_check(root),
    ]


def eval_check(root: Path, threshold: float, max_cost_usd: float) -> ReleaseCheck:
    argv = [
        "claude",
        "plugin",
        "eval",
        "plugins/factory",
        "--no-publish",
        "--trust-plugin",
        "--ablation",
        "none",
        "--threshold",
        str(threshold),
        "--max-cost-usd",
        str(max_cost_usd),
        "--json",
        str(root / ".factory-eval.json"),
    ]
    return command_check("behavior evals", argv, root)
