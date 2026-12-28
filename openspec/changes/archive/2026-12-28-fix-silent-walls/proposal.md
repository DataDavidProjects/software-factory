# Proposal

## Why

The hooks run `python3`. If this is older than 3.10, the hook crashes. Claude Code ignores the crash, so all walls are off with no warning.

## What Changes

- A launcher, `bin/factory`, finds Python 3.10 or later on the PATH.
- If the guard cannot run, the launcher blocks the factory roles. It does not block the main session.
- The skills and roles call `factory` and no longer call `python3 -m factory`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `factory-team`: a guard that cannot run.

## Impact

- `bin/factory`, `hooks.json`, `roles.json`, one skill, three role files, `README.md` and `docs/process.md`.
