from factory_cli.domain.stage import Stage, StageStatus, folder_name
from factory_cli.domain.verdict import Verdict, verdict_from_line
from factory_cli.ports.run_store import RunStore

MISSING_CHECK_REASON = "stage finished without writing a check"


def check_file(stage: Stage) -> str:
    return f"{folder_name(stage)}/check.md"


def read_verdict(store: RunStore, change_id: str, stage: Stage) -> Verdict | None:
    text = store.read_text(change_id, check_file(stage))
    return verdict_from_line(text.splitlines()[0] if text else "") if text is not None else None


def stage_status(store: RunStore, change_id: str, stage: Stage) -> StageStatus:
    if not store.exists(change_id, folder_name(stage)):
        return StageStatus.MISSING
    verdict = read_verdict(store, change_id, stage)
    if verdict is None:
        return StageStatus.RUNNING
    return StageStatus.PASSED if verdict.passed else StageStatus.FAILED


def settle_stage(store: RunStore, change_id: str, stage: Stage) -> Verdict:
    verdict = read_verdict(store, change_id, stage)
    if verdict is not None:
        return verdict
    failure = Verdict(False, MISSING_CHECK_REASON)
    store.write_text(change_id, check_file(stage), failure.to_line() + "\n")
    return failure


def pipeline_status(
    store: RunStore, change_id: str, order: tuple[Stage, ...]
) -> dict[Stage, StageStatus]:
    return {stage: stage_status(store, change_id, stage) for stage in order}


def failure_reason(store: RunStore, change_id: str, stage: Stage) -> str | None:
    verdict = read_verdict(store, change_id, stage)
    return verdict.reason if verdict is not None and not verdict.passed else None
