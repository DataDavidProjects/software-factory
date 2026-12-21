import os
from pathlib import Path

from factory.events import log_event
from factory.hook import run as run_hook
from factory.retro import digest


def root_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command in ("guard", "track"):
        return run_hook(argv)
    if command == "event":
        log_event(root_dir(), argv[1], argv[2] if len(argv) > 2 else "")
        return 0
    if command == "retro":
        print(digest(root_dir()))
        return 0
    print("usage: factory guard | track <event> | event <name> [role] | retro")
    return 2
