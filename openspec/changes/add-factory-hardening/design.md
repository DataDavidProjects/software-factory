## Context

Milestone 3. `add-factory-core` delivers a thin skeleton on the headless worker baseline: it needs only the `claude` CLI, runs on the subscription and ends loops with two guards. This change adds what grows it without changing what it needs: optional runners, a live status and the remaining guards.

Facts from milestone 0 (`docs/environment.md`):

- Orca starts supervised Claude workers under the selected account (`orca orchestration worker-start`), tracks a `--deps` graph, supports decision gates and reports `failed`, `stopped` and `abandoned` states. It exposes no tokens or cost.
- `worker-abandon` leaves the process running; only `worker-stop` ends it.
- The baseline exposes per-model tokens (`modelUsage`) in `--output-format json`.

## Goals / Non-Goals

**Goals:** a project with Orca gets visible parallel workers with no change to its stages; a project without Orca is unaffected; a person can watch a run from files; every remaining loop ends in an escalated, paused or stopped state.

**Non-Goals:** making Orca required; a dashboard or hosted service; changing any stage rule.

## Decisions

### H1. Same contract, many adapters

The contract test suite from `add-factory-core` (dependencies, one worktree per ticket from the dependency's branch, limits, gates, stop, retry, release) runs against every adapter. A feature a tool lacks is supplied inside the factory, so stages never depend on which runner is active. The run report names the runner and the features the factory supplied.

### H2. `auto` picks Orca only when it is installed and eligible

```yaml
runner:
  default: auto                 # auto | subagents (headless claude -p workers) | orca | claude_bg
  required_account: claude.ai   # the selected Orca account must be this login
```

`auto` uses Orca when the CLI is present and the selected account is the claude.ai login, and otherwise the baseline, recording the reason. A pinned runner that is unavailable stops the run; it never falls back silently, so a project that pinned Orca learns it is missing.

### H3. Orca adapter rules

The adapter wraps `run-create`, `task-create` with `--deps`, `worker-start` with the model and effort, `worker-show`, `gate-create` and `gate-resolve`, and parses typed errors such as `task_not_startable`. It ends workers with `worker-stop` only and releases settled workers. A failed worker stays live after it reports, so the adapter releases it. A dependent ticket is started from its dependency's branch with `--base-branch`.

### H4. Observability comes from the run record

The run record is the single source: typed, append-only events (`stage.started`, `worker.started`, `gate.failed`, `review.rejected`, `limit.reached`, `run.paused`, `decision.recorded`). `factory status` reads it and shows, per ticket, the stage, the worker, elapsed time, the last event, retries and limit usage. Each dispatch stores turns, wall time, exit reason and tokens when the runner exposes them (the baseline does, Orca does not); missing values are null and never guessed. An optional exporter port, off by default, can send the same events to an OpenTelemetry backend; the file stays the source of truth.

### H5. The remaining guards

| Guard | Detects | Action |
|---|---|---|
| Review ping-pong | more than `max_review_rounds` reject-and-rework cycles on one ticket | escalate to a person |
| Stage re-entry | a stage entered more than `max_stage_reentries` times in one run | pause |
| Spike loop | more than `max_spikes_per_increment` spike-first outcomes | pause and ask for a decision |
| Gate-block cap | the gate hook blocked one worker `max_gate_blocks_per_worker` times | stop the worker and escalate |
| Stall | no new event from a worker for `stall_minutes` | stop it and mark it lost, never passed |

```yaml
guards:
  max_review_rounds: 2
  max_stage_reentries: 2
  max_spikes_per_increment: 2
  max_gate_blocks_per_worker: 3   # below Claude Code's own cap of 8 stop-hook continuations
  stall_minutes: 10
```

The numbers are examples; measurements from real runs set the shipped defaults.

## Risks / Trade-offs

- **Two runners double the test surface.** Mitigation: one contract suite for all adapters; Orca stays optional so a break in its CLI never blocks the factory.
- **Orca is a moving dependency:** flags can change. Mitigation: one adapter and an adapter test against the installed CLI.
- **Guard false positives:** a guard may stop slow but healthy work. Mitigation: every stop escalates with evidence and thresholds are configuration.

## Open Questions

- Whether `auto` should prefer `claude --bg` over the baseline in some case (milestone 0, task M0.17).
- Which OpenTelemetry backend, if any, the exporter targets first.
