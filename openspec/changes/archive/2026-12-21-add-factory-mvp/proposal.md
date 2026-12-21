## Why

The earlier design built its own pipeline, runner, evals and feedback layers. Claude Code already gives subagents, skills and hooks. A hand-built project, `dimora`, shows that six roles plus one guard hook is enough. The factory keeps only that.

## What Changes

- **BREAKING**: remove the Python engine, the headless runner, the ticket, gate and loop-guard code, the evals layer, the release tooling and all earlier specs and planned changes. Git history keeps them.
- Add six role agents: planner, tester, builder, reviewer, refactorer and retro.
- Add one guard hook that reads a role table (`roles.json`) and blocks writes, reads and shell commands outside a role's limits.
- Add an event log and a retro digest.
- Add one skill, `/factory:slice`, that runs the flow with two human gates.
- Use existing skills for specs, tests, build, review and cleanup.

## Capabilities

### New Capabilities

- `factory-team`: the roles, the guard, the event log, the retro output and the flow.

### Modified Capabilities

None.

## Impact

- The plugin has no dependency except Python 3.10 or later.
- Evals, stacks, signals and a custom runner return only if a trial shows the need.
