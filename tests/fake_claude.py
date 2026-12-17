#!/usr/bin/env python3
import json
import os
import sys
import time
from pathlib import Path


def ticket_id() -> str:
    return Path.cwd().name.split("-", 1)[1] if "-T-" in Path.cwd().name else Path.cwd().name


def next_action(script_dir: Path, ticket: str) -> str:
    path = script_dir / f"{ticket}.txt"
    lines = path.read_text().splitlines() if path.exists() else ["ok"]
    action = lines[0] if lines else "ok"
    path.write_text("\n".join(lines[1:]) + ("\n" if len(lines) > 1 else ""))
    return action


def write_files(action: str, ticket: str) -> None:
    Path(f"{ticket}.txt").write_text("work\n")
    if action == "ok":
        Path(f"done-{Path.cwd().name}.txt").write_text("done\n")
        Path("stray.txt").unlink(missing_ok=True)
    if action == "stray":
        Path("stray.txt").write_text("x\n")


def main() -> int:
    script_dir = Path(os.environ["FAKE_CLAUDE_DIR"])
    ticket = ticket_id()
    action = next_action(script_dir, ticket)
    if action == "hang":
        time.sleep(600)
    if action == "crash":
        print("partial output")
        return 1
    write_files(action, ticket)
    print(
        json.dumps(
            {
                "result": f"{action} {ticket}",
                "num_turns": 3,
                "total_cost_usd": 0.01,
                "is_error": False,
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
