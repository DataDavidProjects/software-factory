import sys
from collections.abc import Callable
from pathlib import Path

from factory_cli import (
    check_cmd,
    cli_commands,
    doctor_cmd,
    eval_cmd,
    init_cmd,
    session_cmd,
    upgrade_cmd,
)
from factory_cli.guard import guarded
from factory_cli.project_config import ConfigError
from factory_cli.settings_file import SettingsError
from factory_cli.version import ManifestError, installed_version

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2

Handler = Callable[[list[str]], int]


def print_version(_: list[str]) -> int:
    print(installed_version())
    return EXIT_OK


def source_from(args: list[str]) -> str | None:
    if "--source" not in args:
        return None
    position = args.index("--source") + 1
    return args[position] if position < len(args) else None


def run_init(args: list[str]) -> int:
    source = source_from(args)
    if source is None:
        print("usage: factory init --source <github owner/repo | git url | path>", file=sys.stderr)
        return EXIT_USAGE
    print(init_cmd.describe(init_cmd.run_init(Path.cwd(), source)))
    return EXIT_OK


def run_doctor(_: list[str]) -> int:
    results = doctor_cmd.run_doctor(Path.cwd())
    print(doctor_cmd.describe(results))
    return EXIT_FAILED if doctor_cmd.has_failure(results) else EXIT_OK


def ask_confirmation(plan: str) -> bool:
    print(plan)
    try:
        answer = input("apply? [y/N] ")
    except EOFError:
        return False
    return answer.strip().lower() == "y"


def accept_all(plan: str) -> bool:
    print(plan)
    return True


def confirmer(args: list[str]) -> upgrade_cmd.Confirm:
    return accept_all if "--yes" in args else ask_confirmation


def run_upgrade(args: list[str]) -> int:
    print(upgrade_cmd.run_upgrade(Path.cwd(), confirmer(args)))
    return EXIT_OK


def run_check(_: list[str]) -> int:
    print(check_cmd.run_check(Path.cwd()))
    return EXIT_OK


def run_session_start(_: list[str]) -> int:
    for note in session_cmd.session_notes(Path.cwd()):
        print(note)
    return EXIT_OK


def print_usage(_: list[str]) -> int:
    print(
        "usage: factory --version | init | doctor | check | upgrade | plan-check | tickets-check | approve-plan | run | status | report | gate | eval",
        file=sys.stderr,
    )
    return EXIT_USAGE


COMMANDS: dict[str, Handler] = {
    "--version": print_version,
    "init": run_init,
    "doctor": run_doctor,
    "upgrade": guarded(run_upgrade),
    "check": guarded(run_check),
    "session-start": run_session_start,
    **cli_commands.COMMANDS,
    **eval_cmd.COMMANDS,
}


def command_name(argv: list[str]) -> str:
    return argv[0] if argv else ""


def run_command(argv: list[str]) -> int:
    handler = COMMANDS.get(command_name(argv), print_usage)
    return handler(argv[1:])


def main(argv: list[str]) -> int:
    try:
        return run_command(argv)
    except (ManifestError, SettingsError, ConfigError) as error:
        print(str(error), file=sys.stderr)
        return EXIT_USAGE
