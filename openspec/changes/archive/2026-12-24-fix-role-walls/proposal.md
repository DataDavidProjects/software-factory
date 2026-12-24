# Proposal

## Why

A review showed that the flow cannot run end to end. The tester cannot save the red run, the retro has no path for an epic, and the improver cannot change how a role works. Most roles can also pass their limits through the shell.

## What Changes

- Compare the files with a snapshot when a role ends, and send the role back once to undo a breach.
- Block every factory role when the role table does not load.
- Give each role its approved lessons from `.factory/lessons/<role>.md` at each start.
- **BREAKING**: retro files move from `slices/<N>/` to `.factory/retros/<id>/`.
- Let the tester save `red-run.log`. Stop the planner and ux from editing the role table.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `factory-team`: the end check, the broken table rule, lessons and the retro paths.

## Impact

- `plugins/factory/src/factory/` (`changes.py` is new), `roles.json`, `hooks/hooks.json`, the retro, proposer, improver and tester roles, the slice skill.
