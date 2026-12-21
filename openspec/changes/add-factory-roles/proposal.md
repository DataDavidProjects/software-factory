## Why

A hand-built project, `dimora`, shows that a team of roles works when a hook enforces each role and not only its prompt. Its roles, hook and retro are tied to one project. The factory needs the same pattern as data that any repo can configure.

## What Changes

- Add a role table to `factory.yaml`. Each role has a model, tools, the paths it may write, the paths it may not read, and the commands it may not run.
- Add `factory guard --role <name>`, one generic `PreToolUse` hook that reads the table and exits with code 2 to block. It has no project names in code.
- Add the information barriers as table rows: the tester reads the brief only, reviewers cannot read each other's verdicts, the builder cannot edit locked tests.
- Add six default role profiles: planner, tester, builder, reviewer, refactorer and retro. Each is a short YAML prompt with the same shape: inputs, work, rules, report.
- Log each block as a `wall_block` event in the signals log, so the miner can use it.
- Make the retro role write `proposals.json` with evidence for each item, and never edit a role, hook or test.

## Capabilities

### New Capabilities

- `factory-roles`: the role table, the guard, the barriers, the default profiles and the retro output.

### Modified Capabilities

None.

## Impact

- Reads from `add-factory-core` (roles are profiles) and feeds `add-factory-signals` (`wall_block`) and `add-factory-feedback` (`proposals.json`).
- Mutation review and the test lock are not in this change. Milestone 4 adds them.
- Source of the pattern: `dimora/.claude/agents/*.md` and `.claude/hooks/guard-role.sh`.
