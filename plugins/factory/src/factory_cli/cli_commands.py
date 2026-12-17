import json
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

from factory_cli import wiring
from factory_cli.application import approval
from factory_cli.application.hook_gate import HookOutcome, check_worktree
from factory_cli.application.plan_stage import run_plan_check
from factory_cli.application.report import build_report
from factory_cli.application.starting import refuse_start
from factory_cli.application.status import check_file, pipeline_status
from factory_cli.application.tickets_stage import run_tickets_check
from factory_cli.domain.run import RunStatus
from factory_cli.domain.stage import Stage
from factory_cli.domain.ticket_rules import TicketLimitsView
from factory_cli.domain.ticket_state import TicketRun, TicketStatus
from factory_cli.domain.verdict import Verdict

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_BLOCK = 2

Handler = Callable[[list[str]], int]


def project_root(start: Path | None = None) -> Path:
    here = start or Path.cwd()
    done = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"],
        cwd=here,
        capture_output=True,
        text=True,
        check=False,
    )
    common = Path(done.stdout.strip())
    absolute = common if common.is_absolute() else here / common
    return absolute.resolve().parent


def option(args: list[str], name: str, default: str = "") -> str:
    if name not in args:
        return default
    position = args.index(name) + 1
    return args[position] if position < len(args) else default


def need_change(args: list[str]) -> str | None:
    positional = [a for a in args if not a.startswith("--")]
    return positional[0] if positional else None


def usage(text: str) -> int:
    print(f"usage: factory {text}", file=sys.stderr)
    return EXIT_USAGE


def stage_order(names: tuple[str, ...]) -> tuple[Stage, ...]:
    return tuple(Stage(name) for name in names)


def cmd_plan_check(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("plan-check <change>")
    root = project_root()
    store = wiring.run_store(root)
    verdict = run_plan_check(store, wiring.spec_tool(root), change)
    if verdict.passed:
        approval.request_plan_approval(store, change)
    print(verdict.to_line())
    return EXIT_OK if verdict.passed else EXIT_FAILED


def cmd_tickets_check(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("tickets-check <change>")
    root = project_root()
    config = wiring.project_config(root)
    limits = TicketLimitsView(config.tickets.max_criteria, config.tickets.max_files)
    verdict = run_tickets_check(wiring.run_store(root), wiring.tracker(root), change, limits)
    print(verdict.to_line())
    return EXIT_OK if verdict.passed else EXIT_FAILED


def cmd_approve_plan(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("approve-plan <change> --reason TEXT")
    root = project_root()
    approval.approve_plan(
        wiring.run_store(root),
        wiring.record_log(root),
        wiring.clock(),
        change,
        option(args, "--reason", "approved"),
    )
    print("plan approved")
    return EXIT_OK


def cmd_reject_plan(args: list[str]) -> int:
    change = need_change(args)
    notes = option(args, "--notes")
    if change is None or not notes:
        return usage("reject-plan <change> --notes TEXT")
    root = project_root()
    approval.reject_plan(
        wiring.run_store(root), wiring.record_log(root), wiring.clock(), change, notes
    )
    print("plan rejected; notes stored")
    return EXIT_OK


def final_verdict(states: dict[str, TicketStatus], run_status: RunStatus, reason: str) -> Verdict:
    if run_status is not RunStatus.RUNNING:
        return Verdict(False, f"run {run_status.value}: {reason}")
    pending = [
        tid
        for tid, status in states.items()
        if status not in (TicketStatus.READY_TO_MERGE, TicketStatus.MERGE_APPROVED)
    ]
    return Verdict(False, f"not passed: {', '.join(pending)}") if pending else Verdict(True)


def cmd_run(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("run <change>")
    root = project_root()
    config = wiring.prepare_run(root)
    store = wiring.run_store(root)
    refusal = refuse_start(store, change, Stage.BUILD, stage_order(config.pipeline))
    if refusal:
        print(refusal, file=sys.stderr)
        return EXIT_FAILED
    engine = wiring.build_engine(root, config, change, wiring.tracker(root).load_all(change))
    state = engine.run()
    states = {tid: run.status for tid, run in engine.runs.items()}
    verdict = final_verdict(states, state.status, state.reason)
    for stage in (Stage.BUILD, Stage.GATE):
        store.write_text(change, check_file(stage), verdict.to_line() + "\n")
    print_summary(engine.runs, state.status, state.reason)
    return EXIT_OK if verdict.passed else EXIT_FAILED


def print_summary(runs: Mapping[str, TicketRun], status: RunStatus, reason: str) -> None:
    for ticket_id, run in sorted(runs.items()):
        print(f"{ticket_id}  {run.status.value}  {run.model}  {run.reason}".rstrip())
    print(f"run: {status.value} {reason}".rstrip())


def cmd_status(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("status <change>")
    root = project_root()
    store = wiring.run_store(root)
    config = wiring.project_config(root)
    for stage, status in pipeline_status(store, change, stage_order(config.pipeline)).items():
        print(f"{stage.value:8} {status.value}")
    run = store.read_run(change)
    print(f"run      {run.status.value if run else 'not started'}")
    return EXIT_OK


def cmd_approve_merge(args: list[str]) -> int:
    change = need_change(args)
    ticket = option(args, "--ticket")
    if change is None or not ticket:
        return usage("approve-merge <change> --ticket T-001 --reason TEXT")
    root = project_root()
    config = wiring.project_config(root)
    tickets = wiring.tracker(root).load_all(change)
    engine = wiring.build_engine(root, config, change, tickets)
    engine.load_runs()
    engine.approve_merge(ticket, option(args, "--reason", "approved"))
    print(f"{ticket}: merge approved (nothing was merged; a person merges)")
    return EXIT_OK


def cmd_close(args: list[str]) -> int:
    change = need_change(args)
    ticket = option(args, "--ticket")
    outcome = option(args, "--as", "merged")
    if change is None or not ticket:
        return usage("close <change> --ticket T-001 --as merged|dropped")
    root = project_root()
    config = wiring.project_config(root)
    engine = wiring.build_engine(root, config, change, wiring.tracker(root).load_all(change))
    engine.load_runs()
    engine.close_ticket(ticket, outcome)
    print(f"{ticket}: worktree and branch removed ({outcome})")
    return EXIT_OK


def cmd_report(args: list[str]) -> int:
    change = need_change(args)
    if change is None:
        return usage("report <change>")
    print(build_report(wiring.record_log(project_root()).read_all(change)))
    return EXIT_OK


def hook_cwd() -> Path:
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    payload = json.loads(raw) if raw.strip() else {}
    return Path(payload.get("cwd") or Path.cwd())


def hook_outcome(cwd: Path) -> HookOutcome:
    root = project_root(cwd)
    config = wiring.project_config(root)
    return check_worktree(root, cwd, config, wiring.shell(), wiring.vcs(root))


def cmd_gate(args: list[str]) -> int:
    style = option(args, "--hook")
    outcome = hook_outcome(hook_cwd())
    if not outcome.blocked:
        return EXIT_OK
    if style == "subagent-stop":
        print(json.dumps({"decision": "block", "reason": f"factory gate failed: {outcome.reason}"}))
        return EXIT_OK
    print(f"factory gate failed: {outcome.reason}", file=sys.stderr)
    return EXIT_BLOCK


COMMANDS: dict[str, Handler] = {
    "plan-check": cmd_plan_check,
    "tickets-check": cmd_tickets_check,
    "approve-plan": cmd_approve_plan,
    "reject-plan": cmd_reject_plan,
    "run": cmd_run,
    "status": cmd_status,
    "approve-merge": cmd_approve_merge,
    "close": cmd_close,
    "report": cmd_report,
    "gate": cmd_gate,
}
