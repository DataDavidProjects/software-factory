import argparse
import os
from pathlib import Path

from factory.config import load_config
from factory.events import log_event
from factory.hook import run as run_hook
from factory.mutation import run_batch
from factory.retro import digest
from factory.tally import DEFAULT_REVIEWERS, tally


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
    sub.add_parser("mutations").add_argument("patches", type=Path)
    verdicts = sub.add_parser("tally")
    verdicts.add_argument("folder", type=Path)
    verdicts.add_argument("--mutation-exit", type=int, required=True)
    verdicts.add_argument("--reviewers", default=",".join(DEFAULT_REVIEWERS))
    return parser


def run_tally(folder: Path, mutation_exit: int, reviewers: str) -> int:
    reasons = tally(folder, mutation_exit, tuple(reviewers.split(",")))
    print("SLICE PASSES" if not reasons else "SLICE FAILS: " + "; ".join(reasons))
    return 0 if not reasons else 1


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
    if command == "mutations":
        return run_batch(root_dir(), args.patches, load_config(root_dir()))
    return run_tally(args.folder, args.mutation_exit, args.reviewers)
