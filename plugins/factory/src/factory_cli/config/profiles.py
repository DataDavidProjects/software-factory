from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory_cli.config.loader import ConfigLoadError, project_overrides
from factory_cli.config.models import FactoryConfig, Limits, StageConfig
from factory_cli.ports.agent import Agent
from factory_cli.ports.skills import SkillCatalog


@dataclass(frozen=True)
class RoleProfile:
    stage: str
    agent: str
    model: str
    effort: str
    skills: tuple[str, ...]
    context: tuple[str, ...]


def profile_for(config: FactoryConfig, stage: str) -> RoleProfile:
    chosen = config.stages[stage]
    return RoleProfile(
        stage, chosen.agent, chosen.model, chosen.effort, chosen.skills, chosen.context
    )


def skill_key(name: str) -> str:
    return name.split(":")[-1]


def added_skills(raw: dict[str, Any]) -> list[tuple[str, str]]:
    stages = raw.get("stages", {})
    return [(stage, skill) for stage, body in stages.items() for skill in body.get("skills", [])]


def unknown_skills(raw: dict[str, Any], catalog: SkillCatalog) -> list[tuple[str, str]]:
    installed = {skill_key(name) for name in catalog.installed()}
    return [
        (stage, skill) for stage, skill in added_skills(raw) if skill_key(skill) not in installed
    ]


def check_added_skills(project_file: Path | None, catalog: SkillCatalog) -> None:
    missing = unknown_skills(project_overrides(project_file), catalog)
    if missing:
        listed = ", ".join(f"{stage}: {skill}" for stage, skill in missing)
        raise ConfigLoadError(f"skill not installed ({listed})")


def stage_agent_problem(stage: str, body: StageConfig, agents: dict[str, Agent]) -> str | None:
    agent = agents.get(body.agent)
    if agent is None:
        return f"stage {stage} names agent {body.agent!r} that has no adapter"
    return (
        None
        if body.model in agent.known_aliases()
        else (f"stage {stage} names unknown model alias {body.model!r}")
    )


def check_agents(config: FactoryConfig, agents: dict[str, Agent]) -> None:
    found = (stage_agent_problem(name, body, agents) for name, body in config.stages.items())
    messages = [message for message in found if message]
    if messages:
        raise ConfigLoadError("; ".join(messages))


def effective_limits(config: FactoryConfig, stage: str) -> Limits:
    body = config.stages[stage]
    overrides = {
        key: value
        for key, value in body.model_dump().items()
        if key in Limits.model_fields and value is not None
    }
    return config.limits.model_copy(update=overrides)
