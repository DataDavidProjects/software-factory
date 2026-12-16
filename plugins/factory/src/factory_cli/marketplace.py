import re
from collections.abc import Callable
from pathlib import Path

MarketSource = dict[str, str]

GITHUB_SHORTHAND = re.compile(r"^[\w.-]+/[\w.-]+$")


def is_url(text: str) -> bool:
    return text.startswith(("https://", "git@", "ssh://"))


def is_github_shorthand(text: str) -> bool:
    exists_locally = Path(text).exists()
    return bool(GITHUB_SHORTHAND.match(text)) and not exists_locally


def url_source(text: str) -> MarketSource:
    return {"source": "git", "url": text}


def github_source(text: str) -> MarketSource:
    return {"source": "github", "repo": text}


def directory_source(text: str) -> MarketSource:
    return {"source": "directory", "path": str(Path(text).resolve())}


SOURCE_RULES: list[tuple[Callable[[str], bool], Callable[[str], MarketSource]]] = [
    (is_url, url_source),
    (is_github_shorthand, github_source),
]


def parse_source(text: str) -> MarketSource:
    for matches, build in SOURCE_RULES:
        if matches(text):
            return build(text)
    return directory_source(text)
