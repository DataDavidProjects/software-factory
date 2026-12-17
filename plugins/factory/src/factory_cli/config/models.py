from typing import Literal

from pydantic import BaseModel, ConfigDict

STAGE_NAMES = ("plan", "tickets", "tests", "build", "review", "retro")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class StageConfig(Strict):
    agent: str
    model: str
    effort: str
    skills: tuple[str, ...] = ()
    context: tuple[str, ...] = ()
    max_retries_per_ticket: int | None = None
    max_turns_per_worker: int | None = None
    max_minutes_per_ticket: int | None = None
    max_parallel_workers: int | None = None


class RunnerConfig(Strict):
    default: str
    forbid_env: tuple[str, ...]
    command: str
    permission_mode: str
    allowed_tools: tuple[str, ...]
    poll_seconds: float


class GatesConfig(Strict):
    commands: tuple[str, ...]
    ignore_paths: tuple[str, ...] = ()


class Limits(Strict):
    max_parallel_workers: int
    max_retries_per_ticket: int
    max_turns_per_worker: int
    max_minutes_per_ticket: int
    max_minutes_per_run: int
    max_budget_usd: float | None
    stop_wait_seconds: int
    on_limit: Literal["pause", "stop"]


class Guards(Strict):
    repeat_failure_threshold: int
    circuit_breaker_escalations: int


class TicketLimits(Strict):
    max_criteria: int
    max_files: int


class ModelChoice(Strict):
    model: str
    effort: str


class EvalsConfig(Strict):
    dataset_dir: str
    subject: ModelChoice
    judge: ModelChoice
    max_judge_calls: int
    max_tokens: int
    token_budget_per_case: int
    min_tickets: int = 20
    stages: dict[str, ModelChoice] = {}


class FactorySection(Strict):
    accepted_versions: str


class FactoryConfig(Strict):
    schema_version: int
    factory: FactorySection
    pipeline: tuple[str, ...]
    stages: dict[str, StageConfig]
    runner: RunnerConfig
    escalation: dict[str, str]
    gates: GatesConfig
    limits: Limits
    guards: Guards
    tickets: TicketLimits
    evals: EvalsConfig
