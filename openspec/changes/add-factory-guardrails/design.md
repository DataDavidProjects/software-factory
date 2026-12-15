## Context

Milestone 1c of the software factory (see `docs/vision.md`). The walking skeleton (`add-factory-core`) records every dispatch and decision and caps retries, turns, minutes and workers. This change adds the two things a long-running swarm needs next: seeing what is happening, and stopping loops that a retry cap does not catch.

## Goals / Non-Goals

**Goals:** a person can watch a run from files alone; every loop ends in an escalated, paused or stopped state with a record; every threshold is configuration.

**Non-Goals:** a dashboard or hosted service; cost control beyond the optional estimate in `add-factory-core`; automatic recovery that resumes a paused run on a timer.

## Decisions

### D1. Observability comes from the run record
The run record is the single source: typed, append-only events (`stage.started`, `worker.started`, `gate.failed`, `review.rejected`, `limit.reached`, `run.paused`, `decision.recorded`). `factory status` reads it and shows, per ticket, the stage, the worker, elapsed time, the last event, retries and the current limit usage, so a person can watch a run without opening a transcript. Each dispatch stores turns, wall time, exit reason and, when the runner exposes them, tokens and cost; when it does not, those fields are null and never guessed. An optional exporter port (off by default) can send the same events to an OpenTelemetry backend later; the file stays the source of truth.

### D2. Loop guards are a table of configured rules
A retry cap alone does not stop a loop where each retry fails the same way, where a reviewer and a builder bounce a ticket, or where a stage re-enters itself. Guards are a table of small named rules, each reading configuration:

| Guard | Detects | Action |
|---|---|---|
| Repeat failure | the same gate command fails with the same output hash `repeat_failure_threshold` times | escalate, do not retry |
| Review ping-pong | more than `max_review_rounds` reject-and-rework cycles on one ticket | escalate to a person |
| Stage re-entry | a stage entered more than `max_stage_reentries` times in one run | pause |
| Spike loop | more than `max_spikes_per_increment` spike-first outcomes | pause and ask for a decision |
| Gate-block cap | the gate hook blocked one worker `max_gate_blocks_per_worker` times | stop the worker and escalate |
| Stall | no new event from a worker for `stall_minutes` | stop it and mark it lost, never passed |
| Circuit breaker | `circuit_breaker_escalations` consecutive escalated tickets | stop the run and require a person |

Every guard ends in an escalated, paused or stopped state with a record. None retries silently, and a paused run waits for a person with no timer that resumes it.

Configuration added to `factory.yaml` and the shipped defaults:

```yaml
guards:                           # loop guards; each one is configuration
  max_review_rounds: 2
  max_stage_reentries: 2
  max_spikes_per_increment: 2
  max_gate_blocks_per_worker: 3   # below Claude Code's own cap of 8 stop-hook continuations
  repeat_failure_threshold: 2     # same failing command and same output hash
  stall_minutes: 10               # a worker with no new event
  circuit_breaker_escalations: 3  # consecutive escalated tickets stop the whole run
```

The numbers are examples; the M0 measurements set the shipped defaults.

## Risks / Trade-offs

- **False positives:** a guard may stop a ticket that was making slow progress. Mitigation: every stop escalates to a person with the evidence, and thresholds are configuration.
- **Hash of output is noisy:** timestamps and paths can make two identical failures differ. Mitigation: normalize known noise before hashing and test it with recorded failures.
- **Cost and token data may be unavailable:** the record keeps null, not a guess.

## Open Questions

- Whether Orca or `claude -p --output-format json` exposes tokens and cost per worker (milestone 0, task M0.5).
- Which OpenTelemetry backend, if any, the optional exporter targets first.
