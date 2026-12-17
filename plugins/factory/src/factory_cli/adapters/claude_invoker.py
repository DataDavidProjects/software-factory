import json
import subprocess
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

INVOKE_TIMEOUT_SECONDS = 900


class InvokeError(Exception):
    pass


@dataclass(frozen=True)
class Invocation:
    text: str
    tokens: int | None
    failed: bool


def parse_output(text: str) -> dict[str, object]:
    try:
        data = json.loads(text[text.index("{") :])
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def count_of(usage: Mapping[str, object], key: str) -> int:
    value = usage.get(key)
    return value if isinstance(value, int) else 0


def tokens_from(data: Mapping[str, object]) -> int | None:
    usage = data.get("usage")
    if not isinstance(usage, dict):
        return None
    keys = ("input_tokens", "cache_creation_input_tokens", "output_tokens")
    return sum(count_of(usage, key) for key in keys)


def invocation_from(output: str, code: int) -> Invocation:
    data = parse_output(output)
    result = data.get("result")
    text = result if isinstance(result, str) else output[-300:]
    failed = code != 0 or bool(data.get("is_error")) or not data
    return Invocation(text, tokens_from(data), failed)


class ClaudeInvoker:
    def __init__(self, command: str, env: Mapping[str, str]) -> None:
        self.command = command
        self.env = dict(env)
        self.scratch = Path(tempfile.mkdtemp(prefix="factory-eval-scratch-"))

    def run(self, arguments: list[str], cwd: Path | None = None) -> Invocation:
        try:
            done = subprocess.run(
                [self.command, *arguments],
                cwd=cwd or self.scratch,
                env=self.env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                check=False,
                timeout=INVOKE_TIMEOUT_SECONDS,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise InvokeError(f"claude CLI call failed: {error}") from error
        return invocation_from(done.stdout, done.returncode)


def base_arguments(prompt: str, model_id: str, effort: str, max_turns: int) -> list[str]:
    return [
        "-p",
        prompt,
        "--model",
        model_id,
        "--effort",
        effort,
        "--max-turns",
        str(max_turns),
        "--output-format",
        "json",
    ]
