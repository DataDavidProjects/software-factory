import json
from fnmatch import fnmatch

from factory_cli.application.normalize import output_hash
from factory_cli.domain.gate import CommandResult, GateResult
from factory_cli.domain.stage import Stage, folder_name
from factory_cli.domain.ticket import Ticket
from factory_cli.ports.run_store import RunStore
from factory_cli.ports.shell import Shell
from factory_cli.ports.vcs import Vcs

OUTPUT_TAIL_CHARS = 2000


def is_owned(path: str, owned: tuple[str, ...]) -> bool:
    cleaned = path.strip("/")
    for entry in owned:
        base = entry.strip("/")
        if cleaned == base or cleaned.startswith(base + "/"):
            return True
    return False


def is_ignored(path: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch(path, pattern) for pattern in patterns)


def run_folder_pattern(ticket_id: str) -> str:
    return f".factory/*/{folder_name(Stage.BUILD)}/{ticket_id}/*"


def stray_files(
    changed: tuple[str, ...],
    owned: tuple[str, ...],
    ignore_paths: tuple[str, ...] = (),
) -> tuple[str, ...]:
    return tuple(
        path for path in changed if not is_owned(path, owned) and not is_ignored(path, ignore_paths)
    )


def run_command(shell: Shell, command: str, worktree: str, timeout: int) -> CommandResult:
    result = shell.run(command, worktree, timeout)
    tail = result.output[-OUTPUT_TAIL_CHARS:]
    return CommandResult(command, result.exit_code, tail, output_hash(result.output))


def run_gate(
    shell: Shell,
    vcs: Vcs,
    commands: tuple[str, ...],
    ticket: Ticket,
    worktree: str,
    base: str,
    timeout: int,
    ignore_paths: tuple[str, ...] = (),
) -> GateResult:
    results = tuple(run_command(shell, command, worktree, timeout) for command in commands)
    changed = vcs.changed_files(worktree, base)
    ignored = (*ignore_paths, run_folder_pattern(ticket.id))
    return GateResult(ticket.id, results, stray_files(changed, ticket.owned_files, ignored))


def gate_document(result: GateResult) -> str:
    body = {
        "v": 1,
        "ticket": result.ticket_id,
        "passed": result.passed,
        "stray_files": list(result.stray_files),
        "commands": [
            {"command": c.command, "exit_code": c.exit_code, "output_tail": c.output_tail}
            for c in result.commands
        ],
    }
    return json.dumps(body, indent=2) + "\n"


def write_gate_result(store: RunStore, change_id: str, result: GateResult) -> None:
    relative = f"{folder_name(Stage.GATE)}/{result.ticket_id}/gate.json"
    store.write_text(change_id, relative, gate_document(result))


def failure_summary(result: GateResult) -> str:
    parts = [f"command failed: {c.command}" for c in result.failing_commands()]
    parts.extend(f"changed a file outside the ticket: {path}" for path in result.stray_files)
    return "; ".join(parts) or "gate failed"


def failure_hash(result: GateResult) -> str:
    failing = [f"{c.command}:{c.output_hash}" for c in result.failing_commands()]
    failing.extend(f"stray:{path}" for path in result.stray_files)
    return output_hash("\n".join(failing))
