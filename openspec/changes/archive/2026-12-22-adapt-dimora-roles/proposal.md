## Why

The `dimora` project grew its role team. The factory takes the generic parts: a split retro, real token logs, a mutation batch and a UX role.

## What Changes

- Add roles ux, proposer and improver. Retro now writes facts only.
- Log real tokens per role at subagent stop.
- Add `factory mutations` and `factory tally` as code, driven by `.factory/config.json`.
- Check shell commands per segment, and let a project deny commands for every role.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `factory-team`: new roles, token log, mutation batch, tally and segment checks.

## Impact

Python tools only, standard library. Project settings move to `.factory/config.json`.
