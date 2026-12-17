import json
import os
import subprocess
from pathlib import Path

import pytest
from factory_cli.adapters.file_run_history import FileRunHistory
from factory_cli.application.eval_from_runs import collect, describe_flips, describe_metrics
from factory_cli.cli import main
from factory_cli.domain.eval_runs import TicketFacts, flips_between, metrics_by_tier
from factory_cli.init_cmd import run_init

SOURCE = "someone/software-factory"


def dispatch(ticket: str, number: int, model: str, outcome: str, retry: int) -> dict[str, object]:
    return {
        "kind": "dispatch",
        "id": f"D-{number:03d}",
        "ticket": ticket,
        "model": model,
        "outcome": outcome,
        "retry": retry,
        "origin": None if retry == 0 else f"D-{number - 1:03d}",
    }


def decision(ticket: str, name: str) -> dict[str, object]:
    return {"kind": "decision", "decision": name, "artifact": ticket}


def write_change(
    root: Path, change: str, records: list[dict[str, object]], tokens: dict[str, int]
) -> None:
    folder = root / ".factory" / change
    folder.mkdir(parents=True)
    (folder / "records.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n")
    for ticket, count in tokens.items():
        build = folder / "05_build" / ticket
        build.mkdir(parents=True)
        usage = {"input_tokens": count, "cache_creation_input_tokens": 0, "output_tokens": 0}
        (build / "worker.json").write_text(json.dumps({"usage": usage}))


def seed(root: Path) -> None:
    write_change(
        root,
        "a",
        [
            dispatch("T-001", 1, "haiku", "passed", 0),
            decision("T-001", "approve_merge"),
            dispatch("T-002", 2, "haiku", "failed", 0),
            decision("T-002", "tier_escalation"),
            dispatch("T-002", 3, "sonnet", "passed", 1),
        ],
        {"T-001": 100},
    )


def test_the_reader_builds_facts_from_a_stored_run(tmp_path: Path) -> None:
    seed(tmp_path)
    facts = FileRunHistory(tmp_path).tickets("a")
    first, second = facts
    assert (first.tier, first.first_pass, first.approved, first.tokens) == (
        "haiku",
        True,
        True,
        100,
    )
    assert (second.first_pass, second.retries, second.escalated, second.tokens) == (
        False,
        1,
        True,
        None,
    )


def test_a_missing_worker_log_gives_null_tokens_not_zero(tmp_path: Path) -> None:
    seed(tmp_path)
    metrics = metrics_by_tier(FileRunHistory(tmp_path).tickets("a"))[0]
    assert metrics.tokens == 100
    assert metrics.tokens_known == 1
    assert metrics.tokens_per_ticket == 100


def test_a_small_tier_gets_counts_and_no_ranking(tmp_path: Path) -> None:
    seed(tmp_path)
    text = describe_metrics(collect(FileRunHistory(tmp_path), ()), minimum=20)
    assert "haiku: 2 tickets, not enough data (minimum 20); no ranking" in text
    assert "first-pass" not in text


def test_a_tier_with_enough_tickets_is_ranked(tmp_path: Path) -> None:
    seed(tmp_path)
    text = describe_metrics(collect(FileRunHistory(tmp_path), ()), minimum=2)
    assert "haiku: 2 tickets, first-pass 50% (1/2)" in text
    assert "escalated 50%" in text
    assert "approved 50%" in text


def fact(ticket: str, passed: bool) -> TicketFacts:
    return TicketFacts("c", ticket, "haiku", passed, 0, False, False, None)


def test_flips_list_regressions_first() -> None:
    before = (fact("T-001", False), fact("T-002", True), fact("T-003", True))
    after = (fact("T-001", True), fact("T-002", False), fact("T-003", True))
    flips = flips_between(before, after)
    assert [(f.ticket_id, f.is_regression) for f in flips] == [("T-002", True), ("T-001", False)]
    text = describe_flips(before, after)
    assert text.index("T-002: pass to fail") < text.index("T-001: fail to pass")


def test_from_runs_makes_no_claude_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    run_init(tmp_path, SOURCE)
    seed(tmp_path)
    marker = tmp_path / "called"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(f"#!/bin/sh\ntouch {marker}\n")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.chdir(tmp_path)
    assert main(["eval", "from-runs", "--min-tickets", "1"]) == 0
    assert "haiku" in capsys.readouterr().out
    assert not marker.exists()
