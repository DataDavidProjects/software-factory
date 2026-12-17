## Why

Milestone 3 of the software factory (`docs/vision.md`). The thin skeleton (`add-factory-core`) runs on the headless worker baseline that every user has. This change grows it: faster, visible runners where they are installed, the full set of loop guards and a live status, without making any of them required.

## What Changes

- Add Orca workers and `claude --bg` sessions as optional runner adapters behind the existing port, chosen by `runner.default: auto` and passing the same contract tests as the baseline.
- Require the Orca account to be the claude.ai subscription login, and never use Orca's abandon command.
- Add typed events, per-dispatch metrics, a live `factory status` derived from the run record, and an optional exporter that is off by default.
- Add the remaining loop guards: review ping-pong, stage re-entry, spike loop, gate-block cap and stall.
- Make `factory doctor` report the optional runners as information.

## Capabilities

### New Capabilities

- `factory-observability`: typed events, metrics, live status, optional exporter.

### Modified Capabilities

- `factory-runner`: optional adapters, automatic runner choice, one contract for every adapter, Orca account and stop rules.
- `factory-loop-guard`: rework-cycle bounds and stalled-worker stops.
- `factory-project-install`: doctor reports the optional runners.

## Impact

- Adds `runner` selection and the remaining `guards` keys to `factory.yaml`; no new required dependency. The `orca` CLI stays optional.
- Depends on `add-factory-core` (milestone 2) being in use on at least one real feature, so the hardening follows measured need, not guesses.
