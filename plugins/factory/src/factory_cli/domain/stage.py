from enum import Enum


class Stage(str, Enum):
    PLAN = "plan"
    TICKETS = "tickets"
    BUILD = "build"
    GATE = "gate"


class StageStatus(str, Enum):
    MISSING = "missing"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"


DEFAULT_ORDER: tuple[Stage, ...] = (Stage.PLAN, Stage.TICKETS, Stage.BUILD, Stage.GATE)

FOLDER_NAMES: dict[Stage, str] = {
    Stage.PLAN: "01_plan",
    Stage.TICKETS: "03_tickets",
    Stage.BUILD: "05_build",
    Stage.GATE: "06_gate",
}


def folder_name(stage: Stage) -> str:
    return FOLDER_NAMES[stage]
