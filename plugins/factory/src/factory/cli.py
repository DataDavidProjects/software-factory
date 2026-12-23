import argparse
import os
from pathlib import Path

from factory.events import log_event
from factory.hook import run as run_hook
from factory.retro import digest


def root_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("guard", "role-end", "track"):
        sub.add_parser(name).add_argument("rest", nargs="*")
    event = sub.add_parser("event")
    event.add_argument("name")
    event.add_argument("role", nargs="?", default="")
    retro = sub.add_parser("retro")
    retro.add_argument("slice_dir", nargs="?")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    command = str(args.command)
    if command in ("guard", "role-end", "track"):
        return run_hook([command, *args.rest])
    if command == "event":
        log_event(root_dir(), args.name, args.role)
        return 0
    if command == "retro":
        print(digest(root_dir(), args.slice_dir))
        return 0
    return 0
