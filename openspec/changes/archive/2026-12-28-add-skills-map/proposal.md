# Proposal

## Why

Each project needs its own skills. A role can find them, but nothing tells it which skills matter in this project.

## What Changes

- `.factory/config.json` can map a role to skill names.
- The start hook gives each role its list, before the lessons.
- The first `/factory:plan` of a project proposes the map. The user approves it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `factory-team`: skills per role.

## Impact

- New `skills.py`, `hook.py`, the plan and slice skills, `README.md` and `docs/process.md`.
