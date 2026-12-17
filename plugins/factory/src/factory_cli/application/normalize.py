import hashlib
import re

TAIL_LINES = 40

NOISE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?Z?"), "<time>"),
    (re.compile(r"\b\d{2}:\d{2}:\d{2}(\.\d+)?\b"), "<time>"),
    (re.compile(r"\b\d+(\.\d+)?\s?(ms|s|sec|seconds)\b"), "<duration>"),
    (re.compile(r"0x[0-9a-fA-F]+"), "<addr>"),
    (re.compile(r"\b[0-9a-f]{7,40}\b"), "<hex>"),
    (re.compile(r"(?<![\w<])/[\w.\-/]+"), "<path>"),
    (re.compile(r"\btmp[\w]{6,}\b"), "<tmp>"),
)


def normalize_output(text: str) -> str:
    cleaned = text
    for pattern, replacement in NOISE_RULES:
        cleaned = pattern.sub(replacement, cleaned)
    lines = [line.rstrip() for line in cleaned.splitlines() if line.strip()]
    return "\n".join(lines[-TAIL_LINES:])


def output_hash(text: str) -> str:
    return hashlib.sha256(normalize_output(text).encode("utf-8")).hexdigest()[:16]
