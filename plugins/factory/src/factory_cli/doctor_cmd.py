import json
import os
import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from factory_cli import wiring
from factory_cli.application.icm import broken_references
from factory_cli.application.subscription_guard import SubscriptionError, ensure_subscription
from factory_cli.compat import schema_note, version_check
from factory_cli.paths import manifest_path, plugin_root
from factory_cli.project import ProjectPaths
from factory_cli.project_config import ConfigError, load_project_config
from factory_cli.settings_file import SettingsError, is_registered, read_settings
from factory_cli.version import installed_version

OK = "ok"
WARN = "warn"
FAIL = "fail"
INFO = "info"

VERSION_PATTERN = re.compile(r"(\d+)\.(\d+)\.(\d+)")


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    detail: str


def parse_version(text: str) -> tuple[int, int, int] | None:
    match = VERSION_PATTERN.search(text)
    if match is None:
        return None
    major, minor, patch = (int(part) for part in match.groups())
    return major, minor, patch


def minimum_claude_version() -> str:
    manifest = json.loads(manifest_path(plugin_root()).read_text(encoding="utf-8"))
    engines = manifest.get("engines", {})
    return str(engines.get("claude-code", ">=0.0.0"))


def installed_claude_version() -> str | None:
    if shutil.which("claude") is None:
        return None
    done = subprocess.run(["claude", "--version"], capture_output=True, text=True, check=False)
    return done.stdout.strip()


def check_uv(_: ProjectPaths) -> CheckResult:
    found = shutil.which("uv") is not None
    detail = "uv found" if found else "install uv: https://docs.astral.sh/uv/"
    return CheckResult("uv", OK if found else FAIL, detail)


def claude_compat(installed: str | None, required: str) -> CheckResult:
    have = parse_version(installed or "")
    need = parse_version(required)
    if have is None or need is None:
        return CheckResult("claude-code", WARN, "claude version could not be read")
    detail = f"installed {installed}, requires {required}"
    return CheckResult("claude-code", OK if have >= need else FAIL, detail)


def check_claude(_: ProjectPaths) -> CheckResult:
    return claude_compat(installed_claude_version(), minimum_claude_version())


def check_factory_yaml(paths: ProjectPaths) -> CheckResult:
    present = paths.factory_yaml.exists()
    detail = "factory.yaml present" if present else "missing: run `factory init`"
    return CheckResult("factory.yaml", OK if present else FAIL, detail)


def check_registration(paths: ProjectPaths) -> CheckResult:
    try:
        registered = is_registered(read_settings(paths.settings))
    except SettingsError as error:
        return CheckResult("marketplace", FAIL, str(error))
    detail = "registered" if registered else "not registered: run `factory init`"
    return CheckResult("marketplace", OK if registered else FAIL, detail)


def check_pin(paths: ProjectPaths) -> CheckResult:
    try:
        config = load_project_config(paths.root)
    except ConfigError as error:
        return CheckResult("version pin", FAIL, str(error))
    result = version_check(config, installed_version())
    return CheckResult("version pin", OK if result.ok else FAIL, result.message)


def check_schema(paths: ProjectPaths) -> CheckResult:
    try:
        note = schema_note(load_project_config(paths.root))
    except ConfigError as error:
        return CheckResult("schema", FAIL, str(error))
    return CheckResult("schema", OK if note is None else WARN, note or "schema is current")


def check_cli(name: str) -> CheckResult:
    found = shutil.which(name) is not None
    return CheckResult(
        f"{name} CLI", OK if found else FAIL, f"{name} found" if found else f"{name} not found"
    )


def check_git(_: ProjectPaths) -> CheckResult:
    return check_cli("git")


def check_openspec(_: ProjectPaths) -> CheckResult:
    return check_cli("openspec")


def check_subscription(paths: ProjectPaths) -> CheckResult:
    forbidden = ("ANTHROPIC_API_KEY",)
    try:
        ensure_subscription(os.environ, forbidden, wiring.login_probe())
    except SubscriptionError as error:
        return CheckResult("subscription", FAIL, str(error))
    return CheckResult("subscription", OK, "claude.ai login, no API key variable")


def check_eval_libraries(_: ProjectPaths) -> CheckResult:
    present = wiring.eval_libraries_present()
    detail = "pydantic-evals and deepeval are installed" if present else wiring.EVAL_INSTALL_HINT
    return CheckResult("eval libraries", OK if present else INFO, detail)


def check_contracts(paths: ProjectPaths) -> CheckResult:
    broken = broken_references(paths.factory_dir)
    detail = "stage contract links resolve" if not broken else "broken: " + ", ".join(broken)
    return CheckResult("stage contracts", OK if not broken else FAIL, detail)


CHECKS: list[Callable[[ProjectPaths], CheckResult]] = [
    check_uv,
    check_claude,
    check_factory_yaml,
    check_registration,
    check_pin,
    check_schema,
    check_contracts,
    check_git,
    check_openspec,
    check_subscription,
    check_eval_libraries,
]


def run_doctor(root: Path) -> list[CheckResult]:
    paths = ProjectPaths(root)
    return [check(paths) for check in CHECKS]


def has_failure(results: list[CheckResult]) -> bool:
    return any(result.status == FAIL for result in results)


def describe(results: list[CheckResult]) -> str:
    return "\n".join(f"{result.status:5} {result.name}: {result.detail}" for result in results)
