import re
from collections.abc import Mapping

from factory_cli.domain.dispatch import Dispatch
from factory_cli.domain.errors import DomainError

RECORD_VERSION = 1

ABSOLUTE_PATH = re.compile(r"(?<![\w.~-])(/Users/|/home/|/private/|/var/|/tmp/|[A-Za-z]:\\)")
SECRET = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bap]-[A-Za-z0-9-]{10,})"
)


def string_values(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        return [text for item in value.values() for text in string_values(item)]
    if isinstance(value, (list, tuple)):
        return [text for item in value for text in string_values(item)]
    return []


def absolute_path_in(texts: list[str]) -> str | None:
    return next((text for text in texts if ABSOLUTE_PATH.search(text)), None)


def secret_in(texts: list[str]) -> str | None:
    return next((text for text in texts if SECRET.search(text)), None)


def assert_portable(record: Mapping[str, object]) -> None:
    texts = string_values(record)
    if absolute_path_in(texts) is not None:
        raise DomainError("record holds an absolute path; use paths relative to the repository")
    if secret_in(texts) is not None:
        raise DomainError("record holds a secret pattern")


def dispatch_record(dispatch: Dispatch) -> dict[str, object]:
    return {
        "v": RECORD_VERSION,
        "kind": "dispatch",
        "id": dispatch.id,
        "stage": dispatch.stage.value,
        "ticket": dispatch.ticket_id,
        "agent": dispatch.agent,
        "model": dispatch.model,
        "effort": dispatch.effort,
        "started_at": dispatch.started_at,
        "ended_at": dispatch.ended_at,
        "outcome": dispatch.outcome.value if dispatch.outcome else None,
        "retry": dispatch.retry,
        "origin": dispatch.origin,
    }


def decision_record(
    at: str, decision: str, reason: str, artifact: str, dispatch_id: str | None = None
) -> dict[str, object]:
    return {
        "v": RECORD_VERSION,
        "kind": "decision",
        "at": at,
        "decision": decision,
        "reason": reason,
        "artifact": artifact,
        "dispatch": dispatch_id,
    }


def pause_record(
    at: str, event: str, limit: str, configured: object, observed: object, decision: str
) -> dict[str, object]:
    return {
        "v": RECORD_VERSION,
        "kind": "limit",
        "at": at,
        "event": event,
        "limit": limit,
        "configured": configured,
        "observed": observed,
        "decision": decision,
    }
