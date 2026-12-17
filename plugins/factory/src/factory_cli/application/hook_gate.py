import json
import re
from dataclasses import dataclass
from pathlib import Path

from factory_cli.application.gate import failure_summary, run_gate
from factory_cli.application.ticket_file import parse_ticket
from factory_cli.config.models import FactoryConfig
from factory_cli.domain.stage import Stage, folder_name
from factory_cli.ports.shell import Shell
from factory_cli.ports.vcs import Vcs

WORKTREE_NAME = re.compile(r"^(?P<change>.+)-(?P<ticket>T-\d+)$")
GATE_TIMEOUT_SECONDS = 900


@dataclass(frozen=True)
class HookOutcome:
    blocked: bool
    reason: str


def identify(worktree: Path) -> tuple[str, str] | None:
    match = WORKTREE_NAME.match(worktree.name)
    return (match.group("change"), match.group("ticket")) if match else None


def ticket_text(project_root: Path, change: str, ticket: str) -> str | None:
    path = project_root / ".factory" / change / folder_name(Stage.TICKETS) / f"{ticket}.md"
    return path.read_text(encoding="utf-8") if path.exists() else None


def base_of(project_root: Path, change: str, ticket: str) -> str:
    state = project_root / ".factory" / change / "05_build" / ticket / "state.json"
    if state.exists():
        return str(json.loads(state.read_text(encoding="utf-8")).get("base", "")) or "HEAD"
    return "HEAD"


def check_worktree(
    project_root: Path, worktree: Path, config: FactoryConfig, shell: Shell, vcs: Vcs
) -> HookOutcome:
    identity = identify(worktree)
    if identity is None:
        return HookOutcome(False, "")
    change, ticket_id = identity
    text = ticket_text(project_root, change, ticket_id)
    if text is None:
        return HookOutcome(False, "")
    ticket = parse_ticket(text)
    base = base_of(project_root, change, ticket_id)
    commands = config.gates.commands
    gate = run_gate(
        shell,
        vcs,
        commands,
        ticket,
        str(worktree),
        base,
        GATE_TIMEOUT_SECONDS,
        config.gates.ignore_paths,
    )
    return HookOutcome(not gate.passed, "" if gate.passed else failure_summary(gate))


__all__ = ["HookOutcome", "check_worktree", "identify"]
