from pathlib import Path

import pytest
from factory_cli.adapters.file_tracker import FileTracker
from factory_cli.adapters.json_run_store import JsonRunStore
from factory_cli.application.ticket_file import TicketParseError, parse_ticket, render_ticket
from factory_cli.application.tickets_stage import run_tickets_check
from factory_cli.domain.ticket import Ticket
from factory_cli.domain.ticket_rules import TicketLimitsView, check_ticket_set

LIMITS = TicketLimitsView(max_criteria=5, max_files=8)


def ticket(
    ticket_id: str, files: tuple[str, ...], deps: tuple[str, ...] = (), n: int = 1
) -> Ticket:
    return Ticket(
        id=ticket_id,
        title=f"title {ticket_id}",
        criteria=tuple(f"criterion {i}" for i in range(n)),
        owned_files=files,
        depends_on=deps,
    )


def test_file_round_trip() -> None:
    original = Ticket(
        "T-001", "parse", ("a", "b"), ("src/a.py",), ("T-000",), "spec#1", ("t.py",), "sonnet"
    )
    assert parse_ticket(render_ticket(original)) == original


def test_parse_requires_front_matter() -> None:
    with pytest.raises(TicketParseError):
        parse_ticket("# no front matter")


def test_parse_rejects_a_bad_id() -> None:
    with pytest.raises(TicketParseError, match="T-001"):
        parse_ticket("---\nid: nope\ntitle: x\n---\n")


def test_missing_acceptance_criteria_fails_and_names_the_ticket() -> None:
    problems = check_ticket_set((ticket("T-001", ("a",), n=0),), LIMITS)
    assert any("T-001" in p and "no acceptance criteria" in p for p in problems)


def test_six_criteria_fail_and_ask_for_a_split() -> None:
    problems = check_ticket_set((ticket("T-001", ("a",), n=6),), LIMITS)
    assert any("split" in p and "6" in p for p in problems)


def test_five_criteria_are_accepted() -> None:
    assert check_ticket_set((ticket("T-001", ("a",), n=5),), LIMITS) == []


def test_file_limit() -> None:
    many = tuple(f"f{i}" for i in range(9))
    assert any("owns 9 files" in p for p in check_ticket_set((ticket("T-001", many),), LIMITS))


def test_unknown_dependency_is_named() -> None:
    problems = check_ticket_set((ticket("T-001", ("a",), ("T-009",)),), LIMITS)
    assert any("T-009" in p for p in problems)


def test_cycle_is_listed() -> None:
    tickets = (ticket("T-001", ("a",), ("T-002",)), ticket("T-002", ("b",), ("T-001",)))
    problems = check_ticket_set(tickets, LIMITS)
    assert any("T-001 -> T-002 -> T-001" in p or "T-002 -> T-001 -> T-002" in p for p in problems)


def test_parallel_tickets_may_not_overlap_including_directory_prefixes() -> None:
    tickets = (ticket("T-001", ("src/auth/",)), ticket("T-002", ("src/auth/login.py",)))
    problems = check_ticket_set(tickets, LIMITS)
    assert any("T-001" in p and "T-002" in p and "src/auth" in p for p in problems)


def test_dependent_tickets_may_overlap() -> None:
    tickets = (ticket("T-001", ("src/a.py",)), ticket("T-002", ("src/a.py",), ("T-001",)))
    assert check_ticket_set(tickets, LIMITS) == []


def test_indirect_dependency_also_allows_overlap() -> None:
    tickets = (
        ticket("T-001", ("src/a.py",)),
        ticket("T-002", ("src/b.py",), ("T-001",)),
        ticket("T-003", ("src/a.py",), ("T-002",)),
    )
    assert check_ticket_set(tickets, LIMITS) == []


def test_file_tracker_round_trip(tmp_path: Path) -> None:
    tracker = FileTracker(tmp_path)
    first, second = ticket("T-001", ("a",)), ticket("T-002", ("b",), ("T-001",))
    tracker.save("c1", second)
    tracker.save("c1", first)
    assert tracker.load_all("c1") == (first, second)


def test_tickets_stage_writes_pass_or_fail(tmp_path: Path) -> None:
    store, tracker = JsonRunStore(tmp_path), FileTracker(tmp_path)
    assert not run_tickets_check(store, tracker, "c1", LIMITS).passed
    tracker.save("c1", ticket("T-001", ("a",)))
    assert run_tickets_check(store, tracker, "c1", LIMITS).passed
    assert (store.read_text("c1", "03_tickets/check.md") or "").startswith("pass")
    tracker.save("c1", ticket("T-002", ("b",), n=6))
    assert not run_tickets_check(store, tracker, "c1", LIMITS).passed
