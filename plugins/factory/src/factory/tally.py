import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_REVIEWERS = ("a", "b", "c")


@dataclass(frozen=True)
class Vote:
    verdict: str
    veto: bool
    note: str


def parse_vote(data: object) -> Vote:
    verdict = data.get("verdict") if isinstance(data, dict) else None
    if verdict not in ("PASS", "FAIL"):
        return Vote("FAIL", False, "bad verdict")
    veto = isinstance(data, dict) and data.get("security_veto") is not False
    return Vote(str(verdict), veto, "")


def read_vote(folder: Path, reviewer: str) -> Vote:
    try:
        text = (folder / f"review-{reviewer}.json").read_text(encoding="utf-8")
        return parse_vote(json.loads(text))
    except (OSError, ValueError):
        return Vote("FAIL", False, "missing or unreadable")


def reason_not_all_pass(votes: list[Vote], mutation_exit: int) -> str:
    passes = sum(1 for vote in votes if vote.verdict == "PASS")
    return "" if passes == len(votes) else f"only {passes} of {len(votes)} reviewers say PASS"


def reason_veto(votes: list[Vote], mutation_exit: int) -> str:
    return "security veto" if any(vote.veto for vote in votes) else ""


def reason_mutation(votes: list[Vote], mutation_exit: int) -> str:
    return "" if mutation_exit == 0 else "mutation run is not clean"


REASON_RULES = (reason_not_all_pass, reason_veto, reason_mutation)


def failure_reasons(votes: list[Vote], mutation_exit: int) -> list[str]:
    found = [rule(votes, mutation_exit) for rule in REASON_RULES]
    return [reason for reason in found if reason]


def tally(folder: Path, mutation_exit: int, reviewers: tuple[str, ...]) -> list[str]:
    votes = [read_vote(folder, name) for name in reviewers]
    return failure_reasons(votes, mutation_exit)
