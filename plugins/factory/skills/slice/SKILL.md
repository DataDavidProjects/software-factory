---
name: slice
description: Run one vertical slice through the factory team: plan, test, build, review, refactor, retro. Use for work that adds or changes behavior and that a real team would run through a normal flow.
---
Run one slice of a change. You are the orchestrator. You call the roles in order and stop at each human gate.

## Setup

- Slice files live in `<change dir>/slices/<N>/`. Use `openspec/changes/<change>/` when OpenSpec holds the change. Otherwise use `.factory/<change>/`.
- Project settings are in `.factory/config.json`: `test_command`, `reset_command`, `targeted_command` (with `{files}`), `base_ref`, `knowledge`. If `test_command` is missing, ask the user once and write it.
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
5. Run `factory:reviewer` three times with ids `a`, `b` and `c`. Use different models. Reviewers write audits and patches only.
6. Run `python3 -m factory mutations <slice dir>/mutations/r<round>` once. Resume each reviewer with `report.json` to classify survivors and write the verdict.
7. Run `python3 -m factory tally <slice dir>/verdicts/<round> --mutation-exit <code>`. A round passes only when every reviewer says PASS, no veto is set and the mutation run is clean.
8. On FAIL, send the findings to the builder and run a new round. After 3 rounds, stop and ask the user.
9. `factory:refactorer` cleans the slice. The tests must stay green. For a screen, run `factory:ux` in mode approve on the demo.
10. **Gate:** the user says "solid" or gives corrections.
11. After "solid", run `factory:retro`, then `factory:proposer`. Show `proposals.json`. The user sets each status.
12. Run `factory:improver` for the approved items only.

## Rules

- A guard hook limits each role by `roles.json`. Read the block reason and adapt. Never work around it.
- Use the skills that exist: `/opsx:*`, `mattpocock-skills:tdd`, `ponytail:*`, `code-review`, `simplify`, `security-review`. Do not write new skills for what they cover.
- Evidence beats claims. Run the commands and read the output.
- Run on the Claude subscription. Never set an API key.
