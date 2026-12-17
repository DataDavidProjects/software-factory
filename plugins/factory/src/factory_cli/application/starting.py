from collections.abc import Callable

from factory_cli.application.status import pipeline_status
from factory_cli.domain.stage import Stage, StageStatus
from factory_cli.ports.run_store import RunStore

APPROVAL_FILE = "01_plan/approved.md"

type StartRule = Callable[[RunStore, str, Stage, tuple[Stage, ...]], str | None]


def previous_stage(stage: Stage, order: tuple[Stage, ...]) -> Stage | None:
    position = order.index(stage)
    return order[position - 1] if position > 0 else None


def previous_must_have_passed(
    store: RunStore, change_id: str, stage: Stage, order: tuple[Stage, ...]
) -> str | None:
    before = previous_stage(stage, order)
    if before is None:
        return None
    statuses = pipeline_status(store, change_id, order)
    if statuses[before] is StageStatus.PASSED:
        return None
    return f"cannot start {stage.value}: stage {before.value} has no passing check"


def plan_must_be_approved(
    store: RunStore, change_id: str, stage: Stage, order: tuple[Stage, ...]
) -> str | None:
    comes_after_plan = Stage.PLAN in order and stage is not Stage.PLAN
    if comes_after_plan and not store.exists(change_id, APPROVAL_FILE):
        return f"cannot start {stage.value}: the plan is not approved yet"
    return None


START_RULES: tuple[StartRule, ...] = (previous_must_have_passed, plan_must_be_approved)


def refuse_start(
    store: RunStore, change_id: str, stage: Stage, order: tuple[Stage, ...]
) -> str | None:
    for rule in START_RULES:
        message = rule(store, change_id, stage, order)
        if message:
            return message
    return None
