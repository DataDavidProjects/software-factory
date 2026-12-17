from dataclasses import dataclass
from pathlib import Path

from factory_cli.application.gate import (
    failure_hash,
    failure_summary,
    run_gate,
    write_gate_result,
)
from factory_cli.application.guards import (
    GuardAction,
    GuardContext,
    GuardDecision,
    evaluate_guards,
    register_failure,
)
from factory_cli.application.limits import RunProgress, first_limit_hit
from factory_cli.application.prompts import load_prompt, render
from factory_cli.application.ticket_file import render_ticket
from factory_cli.application.ticket_runs import load_ticket_run, save_ticket_run
from factory_cli.application.worktrees import branch_name, choose_base, worktree_path
from factory_cli.config.models import FactoryConfig, Limits
from factory_cli.config.profiles import effective_limits
from factory_cli.domain.dispatch import Dispatch, Outcome
from factory_cli.domain.policy import next_tier, starting_model
from factory_cli.domain.records import decision_record, dispatch_record, pause_record
from factory_cli.domain.run import RunState, RunStatus
from factory_cli.domain.stage import Stage
from factory_cli.domain.ticket import Ticket
from factory_cli.domain.ticket_state import TicketRun, TicketStatus
from factory_cli.ports.clock import Clock
from factory_cli.ports.records import RecordLog
from factory_cli.ports.run_store import RunStore
from factory_cli.ports.runner import Liveness, Runner, WorkerHandle, WorkerReport, WorkerSpec
from factory_cli.ports.shell import Shell
from factory_cli.ports.vcs import Vcs

STAGE = "build"
GATE_TIMEOUT_SECONDS = 900


@dataclass
class EngineDeps:
    config: FactoryConfig
    runner: Runner
    vcs: Vcs
    shell: Shell
    store: RunStore
    records: RecordLog
    clock: Clock
    project_root: Path


class BuildEngine:
    def __init__(self, deps: EngineDeps, change_id: str, tickets: tuple[Ticket, ...]) -> None:
        self.deps = deps
        self.change_id = change_id
        self.tickets = {ticket.id: ticket for ticket in tickets}
        self.limits: Limits = effective_limits(deps.config, STAGE)
        self.runs: dict[str, TicketRun] = {}
        self.handles: dict[str, WorkerHandle] = {}
        self.open_dispatch: dict[str, Dispatch] = {}
        self.started_at: dict[str, float] = {}
        self.settled: list[TicketStatus] = []
        self.cost_usd = 0.0
        self.run_started = deps.clock.monotonic()
        self.run_base = deps.vcs.current_branch()
        self.state = deps.store.read_run(change_id) or RunState(change_id)

    # ---- running -------------------------------------------------------
    def run(self) -> RunState:
        self.load_runs()
        while not self.is_idle():
            self.tick()
            if not self.is_idle():
                self.deps.clock.sleep(self.deps.config.runner.poll_seconds)
        return self.state

    def load_runs(self) -> None:
        for ticket in self.tickets.values():
            saved = load_ticket_run(self.deps.store, self.change_id, ticket.id)
            self.runs[ticket.id] = saved or self.new_run(ticket)

    def new_run(self, ticket: Ticket) -> TicketRun:
        stage = self.deps.config.stages[STAGE]
        model = starting_model(ticket.model_override, stage.model)
        return TicketRun(ticket.id, model=model, effort=stage.effort)

    def tick(self) -> None:
        self.poll_workers()
        self.enforce_limits()
        self.block_dependents()
        if self.state.status is RunStatus.RUNNING:
            self.start_ready()

    def is_idle(self) -> bool:
        if self.handles:
            return False
        if self.state.status is not RunStatus.RUNNING:
            return True
        return all(run.is_terminal for run in self.runs.values())

    # ---- polling and settling -------------------------------------------
    def poll_workers(self) -> None:
        for ticket_id, handle in list(self.handles.items()):
            report = self.deps.runner.poll(handle)
            if report is not None:
                self.settle(ticket_id, handle, report)

    def settle(self, ticket_id: str, handle: WorkerHandle, report: WorkerReport) -> None:
        self.cost_usd += report.cost_usd or 0.0
        self.handles.pop(ticket_id, None)
        try:
            self.record_result(ticket_id, report)
        finally:
            self.deps.runner.release(handle)

    def record_result(self, ticket_id: str, report: WorkerReport) -> None:
        if report.finished:
            self.after_worker_finished(ticket_id)
        else:
            self.after_worker_lost(ticket_id, report)

    def after_worker_finished(self, ticket_id: str) -> None:
        run, ticket = self.runs[ticket_id], self.tickets[ticket_id]
        config = self.deps.config
        absolute = str(self.deps.project_root / run.worktree)
        gate = run_gate(
            self.deps.shell,
            self.deps.vcs,
            config.gates.commands,
            ticket,
            absolute,
            self.base_of(run),
            GATE_TIMEOUT_SECONDS,
            config.gates.ignore_paths,
        )
        write_gate_result(self.deps.store, self.change_id, gate)
        if gate.passed:
            self.pass_ticket(run, ticket)
        else:
            self.fail_gate(run, failure_summary(gate), failure_hash(gate))

    def base_of(self, run: TicketRun) -> str:
        return run.base or self.run_base

    def pass_ticket(self, run: TicketRun, ticket: Ticket) -> None:
        self.deps.vcs.commit_all(run.worktree, f"feat({ticket.id}): {ticket.title}")
        self.close_dispatch(run, Outcome.PASSED)
        self.update(run.with_changes(status=TicketStatus.READY_TO_MERGE, reason=""))
        self.settled.append(TicketStatus.READY_TO_MERGE)

    def fail_gate(self, run: TicketRun, summary: str, new_hash: str) -> None:
        self.close_dispatch(run, Outcome.FAILED)
        failed = register_failure(run, new_hash)
        decisions = self.guard_decisions(failed)
        ticket_guard = [d for d in decisions if d.action is GuardAction.ESCALATE_TICKET]
        if ticket_guard:
            self.escalate(failed, ticket_guard[0].reason)
        else:
            self.retry_or_escalate(failed, summary, escalate_tier=True)

    def after_worker_lost(self, ticket_id: str, report: WorkerReport) -> None:
        run = self.runs[ticket_id]
        self.close_dispatch(run, Outcome.LOST)
        if report.rate_limited:
            self.pause_for_rate_limit(run, report)
            return
        reason = f"worker stopped without a result (exit {report.exit_code})"
        self.retry_or_escalate(run, reason, escalate_tier=False)

    def pause_for_rate_limit(self, run: TicketRun, report: WorkerReport) -> None:
        note = report.summary.strip() or "usage limit reached"
        record = pause_record(
            self.deps.clock.now(), "limit_reached", "subscription_usage", "-", note, "waiting"
        )
        self.deps.records.append(self.change_id, record)
        self.update(run.with_changes(status=TicketStatus.PENDING, reason="rate limited"))
        self.set_state(RunStatus.PAUSED, f"subscription usage limit: {note}")

    def retry_or_escalate(self, run: TicketRun, reason: str, escalate_tier: bool) -> None:
        if run.retries >= self.limits.max_retries_per_ticket:
            self.escalate(run, f"{reason}; retry cap reached")
            return
        model = self.retry_model(run, escalate_tier)
        if model is None:
            self.escalate(run, f"{reason}; top tier reached")
            return
        self.note_escalation(run, model)
        retried = run.with_changes(
            status=TicketStatus.PENDING, model=model, retries=run.retries + 1, reason=reason
        )
        self.update(retried)

    def retry_model(self, run: TicketRun, escalate_tier: bool) -> str | None:
        if not escalate_tier:
            return run.model
        return next_tier(run.model, self.deps.config.escalation)

    def note_escalation(self, run: TicketRun, model: str) -> None:
        if model != run.model:
            reason = f"{run.model} -> {model}"
            record = decision_record(
                self.deps.clock.now(), "tier_escalation", reason, run.ticket_id
            )
            self.deps.records.append(self.change_id, record)

    def escalate(self, run: TicketRun, reason: str) -> None:
        self.update(run.with_changes(status=TicketStatus.ESCALATED, reason=reason))
        self.settled.append(TicketStatus.ESCALATED)
        now = self.deps.clock.now()
        self.deps.records.append(
            self.change_id, decision_record(now, "escalate_to_person", reason, run.ticket_id)
        )
        self.apply_run_guards(run)

    # ---- guards ---------------------------------------------------------
    def guard_decisions(self, run: TicketRun) -> list[GuardDecision]:
        context = GuardContext(run, tuple(self.settled), self.deps.config.guards)
        return evaluate_guards(context)

    def apply_run_guards(self, run: TicketRun) -> None:
        stops = [d for d in self.guard_decisions(run) if d.action is GuardAction.STOP_RUN]
        if stops:
            self.stop_run(stops[0].reason)

    def stop_run(self, reason: str) -> None:
        self.set_state(RunStatus.STOPPED, reason)
        for ticket_id, handle in list(self.handles.items()):
            self.stop_worker(ticket_id, handle)

    # ---- limits, pause, resume ------------------------------------------
    def progress(self) -> RunProgress:
        now = self.deps.clock.monotonic()
        minutes = {tid: (now - self.started_at[tid]) / 60 for tid in self.handles}
        return RunProgress((now - self.run_started) / 60, minutes, self.cost_usd)

    def enforce_limits(self) -> None:
        if self.state.status is not RunStatus.RUNNING:
            return
        hit = first_limit_hit(self.limits, self.progress())
        if hit is None:
            return
        status = RunStatus.PAUSED if self.limits.on_limit == "pause" else RunStatus.STOPPED
        record = pause_record(
            self.deps.clock.now(),
            "limit_reached",
            hit.limit,
            hit.configured,
            hit.observed,
            "waiting",
        )
        self.deps.records.append(self.change_id, record)
        self.set_state(status, f"limit reached: {hit.limit}")
        if status is RunStatus.STOPPED:
            self.stop_run(f"limit reached: {hit.limit}")

    def resume(self, decision: str) -> None:
        paused = self.state.status is RunStatus.PAUSED
        if not paused:
            return
        record = pause_record(self.deps.clock.now(), "resumed", "-", "-", "-", decision)
        self.deps.records.append(self.change_id, record)
        self.set_state(RunStatus.RUNNING, "")

    def set_state(self, status: RunStatus, reason: str) -> None:
        self.state = self.state.with_status(status, reason)
        self.deps.store.write_run(self.state)

    # ---- stopping --------------------------------------------------------
    def stop_worker(self, ticket_id: str, handle: WorkerHandle) -> bool:
        self.deps.runner.stop(handle)
        if self.wait_for_exit(handle):
            self.mark_stopped(ticket_id, handle)
            return True
        self.pause_for_live_worker(ticket_id)
        return False

    def wait_for_exit(self, handle: WorkerHandle) -> bool:
        clock = self.deps.clock
        deadline = clock.monotonic() + self.limits.stop_wait_seconds
        while clock.monotonic() < deadline:
            if self.deps.runner.liveness(handle) is Liveness.EXITED:
                return True
            clock.sleep(self.deps.config.runner.poll_seconds)
        return self.deps.runner.liveness(handle) is Liveness.EXITED

    def mark_stopped(self, ticket_id: str, handle: WorkerHandle) -> None:
        run = self.runs[ticket_id]
        self.close_dispatch(run, Outcome.LOST)
        self.deps.runner.release(handle)
        self.handles.pop(ticket_id, None)
        self.update(
            run.with_changes(status=TicketStatus.PENDING, reason="stopped; lost, not passed")
        )

    def pause_for_live_worker(self, ticket_id: str) -> None:
        reason = f"worker for {ticket_id} may still be running; a person must end it"
        self.set_state(RunStatus.PAUSED, reason)

    # ---- dependents and starting ------------------------------------------
    def dependencies_of(self, ticket: Ticket) -> list[TicketRun]:
        return [self.runs[dep] for dep in ticket.depends_on]

    def block_dependents(self) -> None:
        for ticket in self.tickets.values():
            run = self.runs[ticket.id]
            broken = [d for d in self.dependencies_of(ticket) if self.is_dead_end(d)]
            if run.status is TicketStatus.PENDING and broken:
                reason = f"blocked by {broken[0].ticket_id} ({broken[0].status.value})"
                self.update(run.with_changes(status=TicketStatus.BLOCKED, reason=reason))

    def is_dead_end(self, run: TicketRun) -> bool:
        return run.status in (TicketStatus.ESCALATED, TicketStatus.BLOCKED)

    def is_ready(self, ticket: Ticket) -> bool:
        run = self.runs[ticket.id]
        deps_done = all(dep.is_done for dep in self.dependencies_of(ticket))
        return run.status is TicketStatus.PENDING and deps_done

    def start_ready(self) -> None:
        for ticket in sorted(self.tickets.values(), key=lambda t: t.id):
            if len(self.handles) >= self.limits.max_parallel_workers:
                return
            if self.is_ready(ticket) and self.state.status is RunStatus.RUNNING:
                self.start_ticket(ticket)

    def start_ticket(self, ticket: Ticket) -> None:
        run = self.runs[ticket.id]
        choice = choose_base(self.deps.vcs, ticket, self.dependencies_of(ticket), self.run_base)
        if choice.base is None:
            self.escalate(run, choice.escalate_reason)
            return
        prepared = self.ensure_worktree(run, choice.base)
        self.launch(prepared, ticket)

    def ensure_worktree(self, run: TicketRun, base: str) -> TicketRun:
        if run.worktree:
            return run
        branch = branch_name(self.change_id, run.ticket_id)
        path = worktree_path(self.change_id, run.ticket_id)
        self.deps.vcs.create_worktree(path, branch, base)
        return run.with_changes(branch=branch, worktree=path, base=base)

    def launch(self, run: TicketRun, ticket: Ticket) -> None:
        spec = self.worker_spec(run, ticket)
        handle = self.deps.runner.start(spec)
        self.handles[ticket.id] = handle
        self.started_at[ticket.id] = self.deps.clock.monotonic()
        self.open_dispatch[ticket.id] = self.new_dispatch(run)
        self.update(
            run.with_changes(
                status=TicketStatus.RUNNING, last_dispatch=self.open_dispatch[ticket.id].id
            )
        )

    def worker_spec(self, run: TicketRun, ticket: Ticket) -> WorkerSpec:
        root = self.deps.project_root
        log = root / ".factory" / self.change_id / "05_build" / ticket.id / "worker.json"
        return WorkerSpec(
            ticket.id,
            run.model,
            run.effort,
            self.build_prompt(ticket),
            str(root / run.worktree),
            str(log),
            self.limits.max_turns_per_worker,
        )

    def build_prompt(self, ticket: Ticket) -> str:
        contract_path = self.deps.project_root / ".factory" / "_stages" / "05_build" / "CONTEXT.md"
        contract = contract_path.read_text(encoding="utf-8") if contract_path.exists() else ""
        values = {
            "ticket": render_ticket(ticket),
            "spec_slice": ticket.spec_ref or "(none)",
            "tests": "\n".join(ticket.tests) or "(none)",
            "contract": contract,
        }
        return render(load_prompt("build"), values)

    # ---- dispatch records --------------------------------------------------
    def new_dispatch(self, run: TicketRun) -> Dispatch:
        existing = [
            r for r in self.deps.records.read_all(self.change_id) if r.get("kind") == "dispatch"
        ]
        number = len(existing) + len(self.open_dispatch) + 1
        retry = run.retries
        return Dispatch(
            id=f"D-{number:03d}",
            stage=Stage.BUILD,
            ticket_id=run.ticket_id,
            agent=self.deps.config.stages[STAGE].agent,
            model=run.model,
            effort=run.effort,
            started_at=self.deps.clock.now(),
            ended_at=None,
            outcome=None,
            retry=retry,
            origin=run.last_dispatch if retry > 0 else None,
        )

    def close_dispatch(self, run: TicketRun, outcome: Outcome) -> None:
        opened = self.open_dispatch.pop(run.ticket_id, None)
        if opened is None:
            return
        closed = Dispatch(
            opened.id,
            opened.stage,
            opened.ticket_id,
            opened.agent,
            opened.model,
            opened.effort,
            opened.started_at,
            self.deps.clock.now(),
            outcome,
            opened.retry,
            opened.origin,
        )
        self.deps.records.append(self.change_id, dispatch_record(closed))

    def update(self, run: TicketRun) -> None:
        self.runs[run.ticket_id] = run
        save_ticket_run(self.deps.store, self.change_id, run)

    # ---- merge approval and cleanup -----------------------------------------
    def approve_merge(self, ticket_id: str, reason: str) -> TicketRun:
        run = self.runs[ticket_id]
        if run.status is not TicketStatus.READY_TO_MERGE:
            raise ValueError(f"{ticket_id} is not ready to merge")
        approved = run.with_changes(status=TicketStatus.MERGE_APPROVED, reason=reason)
        self.update(approved)
        record = decision_record(self.deps.clock.now(), "approve_merge", reason, ticket_id)
        self.deps.records.append(self.change_id, record)
        return approved

    def close_ticket(self, ticket_id: str, outcome: str) -> None:
        run = self.runs[ticket_id]
        if run.worktree:
            self.deps.vcs.remove_worktree(run.worktree, run.branch)
        self.update(run.with_changes(worktree="", reason=f"worktree removed ({outcome})"))
        record = decision_record(
            self.deps.clock.now(), f"worktree_removed_{outcome}", outcome, ticket_id
        )
        self.deps.records.append(self.change_id, record)
