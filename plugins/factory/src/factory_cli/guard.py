import sys
from collections.abc import Callable
from pathlib import Path

from factory_cli.compat import version_check
from factory_cli.project_config import ConfigError, load_project_config
from factory_cli.version import installed_version

Handler = Callable[[list[str]], int]
EXIT_STOPPED = 1


def refusal(root: Path) -> str | None:
    try:
        config = load_project_config(root)
    except ConfigError as error:
        return str(error)
    result = version_check(config, installed_version())
    return None if result.ok else result.message


def guarded(handler: Handler) -> Handler:
    def run(args: list[str]) -> int:
        reason = refusal(Path.cwd())
        if reason is None:
            return handler(args)
        print(f"stopped: {reason}", file=sys.stderr)
        return EXIT_STOPPED

    return run
