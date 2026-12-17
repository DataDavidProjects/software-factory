import re
from pathlib import Path

import pytest
from factory_cli.adapters.claude_agent import ClaudeAgent, UnknownAlias, load_claude_agent
from factory_cli.config.loader import ConfigLoadError, load_config
from factory_cli.config.profiles import (
    check_added_skills,
    check_agents,
    effective_limits,
    profile_for,
)
from factory_cli.ports.agent import Agent

SRC = Path(__file__).resolve().parent.parent / "plugins" / "factory" / "src"


class FakeCatalog:
    def __init__(self, *names: str) -> None:
        self.names = frozenset(names)

    def installed(self) -> frozenset[str]:
        return self.names


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "factory.yaml"
    path.write_text(text)
    return path


def test_defaults_load_without_a_project_file() -> None:
    config = load_config(None)
    assert config.stages["plan"].model == "opus"
    assert config.limits.max_parallel_workers == 2
    assert config.pipeline == ("plan", "tickets", "build", "gate")


def test_partial_override_keeps_other_defaults(tmp_path: Path) -> None:
    path = write(tmp_path, "stages:\n  build:\n    model: sonnet\n")
    config = load_config(path)
    assert config.stages["build"].model == "sonnet"
    assert config.stages["build"].effort == "low"
    assert config.stages["plan"].model == "opus"
    assert config.limits.max_retries_per_ticket == 2


def test_unknown_key_is_rejected_and_named(tmp_path: Path) -> None:
    path = write(tmp_path, "limits:\n  max_parallel_workerz: 5\n")
    with pytest.raises(ConfigLoadError, match="max_parallel_workerz"):
        load_config(path)


def test_unknown_stage_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ConfigLoadError, match="unknown stage"):
        load_config(write(tmp_path, "stages:\n  deploy:\n    model: opus\n"))


def test_limit_change_in_configuration_changes_behavior(tmp_path: Path) -> None:
    config = load_config(write(tmp_path, "limits:\n  max_parallel_workers: 5\n"))
    assert config.limits.max_parallel_workers == 5


def test_stage_may_override_a_limit(tmp_path: Path) -> None:
    config = load_config(write(tmp_path, "stages:\n  build:\n    max_retries_per_ticket: 5\n"))
    assert effective_limits(config, "build").max_retries_per_ticket == 5
    assert effective_limits(config, "plan").max_retries_per_ticket == 2


def test_extra_skill_reaches_only_its_own_stage(tmp_path: Path) -> None:
    path = write(tmp_path, "stages:\n  build:\n    skills: [security-review]\n")
    config = load_config(path)
    assert "security-review" in profile_for(config, "build").skills
    assert "test-driven-development" in profile_for(config, "build").skills
    assert "security-review" not in profile_for(config, "plan").skills


def test_unknown_skill_fails_and_names_stage_and_skill(tmp_path: Path) -> None:
    path = write(tmp_path, "stages:\n  build:\n    skills: [ghost-skill]\n")
    with pytest.raises(ConfigLoadError, match="build: ghost-skill"):
        check_added_skills(path, FakeCatalog("other"))


def test_known_skill_passes_with_a_namespace(tmp_path: Path) -> None:
    path = write(tmp_path, "stages:\n  build:\n    skills: [security-review]\n")
    check_added_skills(path, FakeCatalog("pack:security-review"))


def test_agent_without_adapter_fails_naming_the_stage(tmp_path: Path) -> None:
    config = load_config(write(tmp_path, "stages:\n  build:\n    agent: codex\n"))
    agents: dict[str, Agent] = {"claude": load_claude_agent()}
    with pytest.raises(ConfigLoadError, match="stage build"):
        check_agents(config, agents)


def test_unknown_alias_fails_naming_stage_and_alias(tmp_path: Path) -> None:
    config = load_config(write(tmp_path, "stages:\n  build:\n    model: gpt\n"))
    agents: dict[str, Agent] = {"claude": load_claude_agent()}
    with pytest.raises(ConfigLoadError, match="stage build.*gpt"):
        check_agents(config, agents)


def test_claude_agent_resolves_aliases() -> None:
    agent = load_claude_agent()
    assert agent.resolve_model("haiku").startswith("claude-haiku")
    with pytest.raises(UnknownAlias):
        agent.resolve_model("nope")
    assert isinstance(agent, ClaudeAgent) and "max" in agent.efforts


def python_files() -> list[Path]:
    return [path for path in SRC.rglob("*.py") if path.name != "__init__.py"]


def test_no_model_id_is_a_literal_in_code() -> None:
    pattern = re.compile(r"claude-(opus|sonnet|haiku)-")
    offenders = [p.name for p in python_files() if pattern.search(p.read_text())]
    assert offenders == []


def test_no_module_outside_wiring_imports_an_adapter() -> None:
    allowed = {"wiring.py"}
    pattern = re.compile(r"^\s*(from|import)\s+factory_cli\.adapters", re.MULTILINE)
    offenders = [
        p.name
        for p in python_files()
        if p.name not in allowed and "adapters" not in p.parts and pattern.search(p.read_text())
    ]
    assert offenders == []
