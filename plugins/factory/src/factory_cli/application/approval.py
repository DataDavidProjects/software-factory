from factory_cli.application.starting import APPROVAL_FILE
from factory_cli.application.status import check_file
from factory_cli.domain.records import decision_record
from factory_cli.domain.run import RunState, RunStatus
from factory_cli.domain.stage import Stage
from factory_cli.ports.clock import Clock
from factory_cli.ports.records import RecordLog
from factory_cli.ports.run_store import RunStore

REJECTIONS_DIR = "01_plan/rejections"


class ApprovalError(Exception):
    pass


def current_state(store: RunStore, change_id: str) -> RunState:
    return store.read_run(change_id) or RunState(change_id)


def request_plan_approval(store: RunStore, change_id: str) -> RunState:
    waiting = current_state(store, change_id).with_status(RunStatus.WAITING_APPROVAL)
    store.write_run(waiting)
    return waiting


def require_waiting(state: RunState) -> None:
    if state.status is not RunStatus.WAITING_APPROVAL:
        raise ApprovalError("the plan is not waiting for approval")


def approve_plan(
    store: RunStore, records: RecordLog, clock: Clock, change_id: str, reason: str
) -> RunState:
    require_waiting(current_state(store, change_id))
    store.write_text(change_id, APPROVAL_FILE, f"approved: {reason}\n")
    records.append(change_id, decision_record(clock.now(), "approve", reason, "01_plan"))
    running = RunState(change_id, RunStatus.RUNNING)
    store.write_run(running)
    return running


def rejection_count(store: RunStore, change_id: str) -> int:
    present = (store.exists(change_id, f"{REJECTIONS_DIR}/{number}.md") for number in range(1, 100))
    return sum(1 for item in present if item)


def reject_plan(
    store: RunStore, records: RecordLog, clock: Clock, change_id: str, notes: str
) -> RunState:
    require_waiting(current_state(store, change_id))
    number = rejection_count(store, change_id) + 1
    store.write_text(change_id, f"{REJECTIONS_DIR}/{number}.md", notes + "\n")
    store.remove(change_id, check_file(Stage.PLAN))
    records.append(change_id, decision_record(clock.now(), "reject", notes, "01_plan"))
    running = RunState(change_id, RunStatus.RUNNING)
    store.write_run(running)
    return running
