import argparse
import os
from pathlib import Path

from factory.drift import mark_synced, report
from factory.events import log_event
from factory.hook import run as run_hook
from factory.retro import digest


def root_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")


def ticket_detail(ticket: str) -> dict[str, object]:
    return {"ticket": ticket} if ticket else {}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("guard", "session-start", "role-start", "role-end"):
        sub.add_parser(name).add_argument("rest", nargs="*")
    event = sub.add_parser("event")
    event.add_argument("name")
    event.add_argument("role", nargs="?", default="")
    event.add_argument("--ticket", default="")
    sub.add_parser("drift")
    sub.add_parser("synced")
    retro = sub.add_parser("retro")
    retro.add_argument("slice_dir", nargs="?")
    retro.add_argument("--ticket", default="")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    command = str(args.command)
    match command:
        case "guard" | "session-start" | "role-start" | "role-end":
            return run_hook([command, *args.rest])
        case "event":
            log_event(root_dir(), args.name, args.role, **ticket_detail(args.ticket))
        case "retro":
            print(digest(root_dir(), args.slice_dir, args.ticket))
        case "drift":
            print(report(root_dir()))
        case "synced":
            print(mark_synced(root_dir()))
    return 0
