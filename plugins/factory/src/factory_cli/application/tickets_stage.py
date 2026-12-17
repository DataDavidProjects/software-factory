from factory_cli.application.status import check_file
from factory_cli.domain.stage import Stage
from factory_cli.domain.ticket_rules import TicketLimitsView, check_ticket_set
from factory_cli.domain.verdict import Verdict
from factory_cli.ports.run_store import RunStore
from factory_cli.ports.tracker import Tracker


def tickets_verdict(tracker: Tracker, change_id: str, limits: TicketLimitsView) -> Verdict:
    tickets = tracker.load_all(change_id)
    if not tickets:
        return Verdict(False, "no tickets were written")
    problems = check_ticket_set(tickets, limits)
    return Verdict(False, "; ".join(problems)) if problems else Verdict(True)


def run_tickets_check(
    store: RunStore, tracker: Tracker, change_id: str, limits: TicketLimitsView
) -> Verdict:
    verdict = tickets_verdict(tracker, change_id, limits)
    store.write_text(change_id, check_file(Stage.TICKETS), verdict.to_line() + "\n")
    return verdict
