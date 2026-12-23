---
name: slice
description: Run one vertical slice through the factory team: plan, test, build, review, refactor, retro. Use for work that adds or changes behavior and that a real team would run through a normal flow.
---
Run one slice of a change. You are the orchestrator. You call the roles in order and stop at each human gate.

## Setup

- Slice files live in `<change dir>/slices/<N>/`. Use `openspec/changes/<change>/` when OpenSpec holds the change. Otherwise use `.factory/<change>/`.
- Project settings are in `.factory/config.json`: `test_command`, `base_ref` (the reuse ref), `knowledge`. If `test_command` is missing, ask the user once and write it.
- Project limits are in `.factory/roles.json`. They add to the plugin table.
- Give each role the change dir, the slice number, the knowledge folder and the reuse ref if config names them.

## When to use OpenSpec

| Work | Path |
|---|---|
| Adds or changes behavior | OpenSpec first (`/opsx:propose`), then slices |
| Bug fix, refactor, chore | Do not use this skill. Edit directly. |
| One small behavior change | Skip OpenSpec. Use `.factory/<change>/` |

## Flow

1. `python3 -m factory event slice_start lead` (set `PYTHONPATH` to the plugin `src` folder).
2. `factory:planner` writes `brief.md`. For a slice with a screen, run `factory:ux` in mode card too. **Gate:** the user approves the brief.
3. `factory:tester` writes the tests and the red run. Commit the tests. They are now locked.
4. `factory:builder` makes the tests pass. If it reports a wrong test, return to step 3 with the user.
5. Run `factory:reviewer` once, only if the slice touches permissions, personal data, admin, deletion or a new service route. It attacks as each real caller and writes `review-access.md`. Skip it for other slices.
6. If the first line of `review-access.md` is FAIL, send the blocking findings to the builder and run the reviewer again. After 3 rounds, stop and ask the user.
7. `factory:refactorer` cleans the slice. The tests must stay green. For a screen, run `factory:ux` in mode approve on the demo.
8. **Gate:** the user says "solid" or gives corrections.
9. After "solid", run `factory:retro`, then `factory:proposer`. Show `proposals.json`. The user sets each status.
10. Run `factory:improver` for the approved items only.

## Rules

- A guard hook limits each role by `roles.json`. Read the block reason and adapt. Never work around it.
- Use the skills that exist: `/opsx:*`, `mattpocock-skills:tdd`, `ponytail:*`, `code-review`, `simplify`, `security-review`. Do not write new skills for what they cover.
- Evidence beats claims. Run the commands and read the output.
- Run on the Claude subscription. Never set an API key.
