import importlib.util
import os
import shutil
from collections.abc import Mapping
from pathlib import Path

from factory_cli.adapters.claude_agent import load_claude_agent
from factory_cli.adapters.claude_cli_runner import ClaudeCliRunner, clean_env
from factory_cli.adapters.claude_invoker import ClaudeInvoker
from factory_cli.adapters.claude_judge import ClaudeJudge
from factory_cli.adapters.claude_login import ClaudeLoginProbe
from factory_cli.adapters.claude_subject import ClaudeSubject
from factory_cli.adapters.file_run_history import FileRunHistory
from factory_cli.adapters.file_tracker import FileTracker
from factory_cli.adapters.git_cli import GitCli
from factory_cli.adapters.json_run_store import JsonRunStore
from factory_cli.adapters.jsonl_records import JsonlRecords
from factory_cli.adapters.openspec_cli import OpenSpecCli
from factory_cli.adapters.skill_catalog import DirectorySkillCatalog
from factory_cli.adapters.subprocess_shell import SubprocessShell
from factory_cli.adapters.system_clock import SystemClock
from factory_cli.application.budgeted_judge import BudgetedJudge
from factory_cli.application.engine import BuildEngine, EngineDeps
from factory_cli.application.eval_prompts import load_rubric, subject_prompt
from factory_cli.application.eval_run import EvalDeps
from factory_cli.application.eval_settings import ResolvedEvals
from factory_cli.application.subscription_guard import ensure_subscription
from factory_cli.config.loader import load_config
from factory_cli.config.models import FactoryConfig
from factory_cli.config.profiles import check_added_skills, check_agents
from factory_cli.domain.ticket import Ticket
from factory_cli.ports.agent import Agent


def project_config(root: Path) -> FactoryConfig:
    return load_config(root / "factory.yaml")


def agents() -> dict[str, Agent]:
    return {"claude": load_claude_agent()}


class MissingCli(Exception):
    pass


def require_cli(command: str) -> None:
    if shutil.which(command) is None:
        raise MissingCli(f"required CLI not found on PATH: {command}")


def login_probe() -> ClaudeLoginProbe:
    return ClaudeLoginProbe()


def prepare_run(root: Path, env: Mapping[str, str] | None = None) -> FactoryConfig:
    environment = os.environ if env is None else env
    config = project_config(root)
    for command in (config.runner.command, "git", "openspec"):
        require_cli(command)
    check_agents(config, agents())
    check_added_skills(root / "factory.yaml", DirectorySkillCatalog(root, Path.home()))
    ensure_subscription(environment, config.runner.forbid_env, login_probe())
    return config


def build_engine(
    root: Path, config: FactoryConfig, change_id: str, tickets: tuple[Ticket, ...]
) -> BuildEngine:
    claude = load_claude_agent()
    runner = ClaudeCliRunner(config.runner, os.environ, claude.aliases)
    deps = EngineDeps(
        config,
        runner,
        GitCli(root),
        SubprocessShell(),
        JsonRunStore(root),
        JsonlRecords(root),
        SystemClock(),
        root,
    )
    return BuildEngine(deps, change_id, tickets)


def run_store(root: Path) -> JsonRunStore:
    return JsonRunStore(root)


def record_log(root: Path) -> JsonlRecords:
    return JsonlRecords(root)


def tracker(root: Path) -> FileTracker:
    return FileTracker(root)


def spec_tool(root: Path) -> OpenSpecCli:
    return OpenSpecCli(root)


def clock() -> SystemClock:
    return SystemClock()


def vcs(root: Path) -> GitCli:
    return GitCli(root)


def shell() -> SubprocessShell:
    return SubprocessShell()


EVAL_INSTALL_HINT = (
    "the eval libraries are not installed; run: "
    "uv run --with pydantic-evals==2.82.0 --with deepeval==4.3.7 factory eval ..."
)


class EvalLibrariesMissing(Exception):
    pass


def eval_deps(
    root: Path,
    config: FactoryConfig,
    settings: ResolvedEvals,
    judged: bool = False,
    trials: int = 1,
) -> EvalDeps:
    try:
        from factory_cli.adapters.deepeval_judged import DeepEvalScorer
        from factory_cli.adapters.pydantic_evals_checks import PydanticEvalsChecks
    except ImportError as error:
        raise EvalLibrariesMissing(EVAL_INSTALL_HINT) from error
    claude = load_claude_agent()
    invoker = ClaudeInvoker(config.runner.command, clean_env(os.environ, config.runner.forbid_env))
    judge = ClaudeJudge(
        invoker,
        claude.aliases.get(settings.judge.model, settings.judge.model),
        settings.judge.effort,
        settings.judge.model,
    )
    subject = ClaudeSubject(
        invoker,
        config.runner,
        claude.aliases,
        SubprocessShell(),
        config.gates.commands,
        root,
        subject_prompt,
        config.limits.max_turns_per_worker,
    )
    scorer = DeepEvalScorer(load_rubric("ticket_quality"), load_rubric("review_recall"))
    return EvalDeps(
        subject,
        PydanticEvalsChecks(),
        scorer,
        BudgetedJudge(judge, settings.max_judge_calls),
        judged,
        trials,
    )


def eval_libraries_present() -> bool:
    return all(importlib.util.find_spec(name) for name in ("pydantic_evals", "deepeval"))


def run_history(root: Path) -> FileRunHistory:
    return FileRunHistory(root)
