## Why

Milestone 1c of the software factory (`docs/vision.md`). A swarm that runs for a long time must be watchable, and it must not loop. Caps on retries, turns and minutes exist in `add-factory-core`, but they do not catch a ticket that fails the same way every time, a reviewer and a builder that bounce a ticket, or a worker that goes silent.

## What Changes

- Add typed events, per-dispatch metrics, a live `factory status` derived from the record, and an optional exporter port that is off by default.
- Add a table of configured loop guards: repeat failure, review ping-pong, stage re-entry, spike loop, gate-block cap, stall, and a circuit breaker.
- Every guard ends in an escalated, paused or stopped state with a record; nothing retries silently and no timer resumes a paused run.

## Capabilities

### New Capabilities

- `factory-observability`: typed events, metrics, live status, optional exporter.
- `factory-loop-guard`: configured guards against repeating failures, rework cycles, stalls and runaway runs.

### Modified Capabilities

None.

## Impact

- Reads the run record and limits from `add-factory-core`; adds a `guards` section to `factory.yaml`.
- No new runtime dependency; the exporter is optional and off by default.
