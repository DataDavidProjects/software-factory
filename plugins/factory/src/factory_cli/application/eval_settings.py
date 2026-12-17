from dataclasses import dataclass

from factory_cli.config.models import EvalsConfig, ModelChoice
from factory_cli.domain.evals import EvalConfigError
from factory_cli.domain.rules import Rule, problems
from factory_cli.ports.agent import Agent


@dataclass(frozen=True)
class EvalOverrides:
    subject_model: str | None = None
    subject_effort: str | None = None
    judge_model: str | None = None
    judge_effort: str | None = None


@dataclass(frozen=True)
class ResolvedEvals:
    stage: str
    subject: ModelChoice
    judge: ModelChoice
    dataset_dir: str
    max_judge_calls: int
    max_tokens: int
    token_budget_per_case: int


def stage_choice(config: EvalsConfig, stage: str) -> ModelChoice:
    return config.stages.get(stage, config.subject)


def with_overrides(base: ModelChoice, model: str | None, effort: str | None) -> ModelChoice:
    chosen_model = base.model if model is None else model
    chosen_effort = base.effort if effort is None else effort
    return base.model_copy(update={"model": chosen_model, "effort": chosen_effort})


def resolve_evals(
    config: EvalsConfig, stage: str, overrides: EvalOverrides, agent: Agent
) -> ResolvedEvals:
    subject = with_overrides(
        stage_choice(config, stage), overrides.subject_model, overrides.subject_effort
    )
    judge = with_overrides(config.judge, overrides.judge_model, overrides.judge_effort)
    settings = ResolvedEvals(
        stage,
        subject,
        judge,
        config.dataset_dir,
        config.max_judge_calls,
        config.max_tokens,
        config.token_budget_per_case,
    )
    messages = problems(settings_rules(agent), settings)
    if messages:
        raise EvalConfigError("; ".join(messages))
    return settings


def judge_is_set(settings: ResolvedEvals) -> str | None:
    return None if settings.judge.model else "no judge model is configured"


def model_known(agent: Agent, role: str, choice: ModelChoice) -> str | None:
    known = set(agent.known_aliases())
    known |= {agent.resolve_model(alias) for alias in agent.known_aliases()}
    return None if choice.model in known else f"unknown {role} model {choice.model!r}"


def subject_known(agent: Agent) -> Rule[ResolvedEvals]:
    return lambda settings: model_known(agent, "subject", settings.subject)


def judge_known(agent: Agent) -> Rule[ResolvedEvals]:
    def rule(settings: ResolvedEvals) -> str | None:
        return model_known(agent, "judge", settings.judge) if settings.judge.model else None

    return rule


def same_id(agent: Agent, left: str, right: str) -> bool:
    def full(name: str) -> str:
        return agent.resolve_model(name) if name in agent.known_aliases() else name

    return full(left) == full(right)


def judge_is_independent(agent: Agent) -> Rule[ResolvedEvals]:
    def rule(settings: ResolvedEvals) -> str | None:
        if not settings.judge.model:
            return None
        if same_id(agent, settings.judge.model, settings.subject.model):
            return (
                f"judge model {settings.judge.model!r} equals subject model "
                f"{settings.subject.model!r}: use a different judge"
            )
        return None

    return rule


def settings_rules(agent: Agent) -> tuple[Rule[ResolvedEvals], ...]:
    return (judge_is_set, subject_known(agent), judge_known(agent), judge_is_independent(agent))
