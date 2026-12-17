#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path


def next_reply(queue: Path) -> str:
    lines = queue.read_text().splitlines() if queue.exists() else []
    reply = lines[0] if lines else "{}"
    queue.write_text("\n".join(lines[1:]) + ("\n" if len(lines) > 1 else ""))
    return reply


def main() -> int:
    reply = next_reply(Path(os.environ["FAKE_REPLY_QUEUE"]))
    if reply == "CRASH":
        return 1
    usage = {"input_tokens": 10, "cache_creation_input_tokens": 5, "output_tokens": 7}
    print(json.dumps({"result": reply, "is_error": False, "usage": usage}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
