from collections.abc import Callable, Iterable

from factory_cli.domain.errors import DomainError

type Rule[T] = Callable[[T], str | None]


def problems[T](rules: Iterable[Rule[T]], value: T) -> list[str]:
    found = (rule(value) for rule in rules)
    return [message for message in found if message]


def require_valid[T](rules: Iterable[Rule[T]], value: T) -> None:
    messages = problems(rules, value)
    if messages:
        raise DomainError("; ".join(messages))
