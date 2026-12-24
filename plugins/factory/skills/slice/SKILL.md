---
name: slice
description: Build one ticket with the factory team (test, build, review, refactor). Takes a ticket id and stops at built. Use after /factory:plan.
---
Build one ticket. You are the orchestrator. You call the roles in order and stop at each human gate.

## Setup

- Input: a ticket id. The file is under `.factory/tickets/`. Read it first. Give it to every role.
- Refuse the ticket if an id in `after` is not `done`. Tell the user which one.
- If the ticket has no brief, run `factory:planner` in mode slice. Slice files live in `<change dir>/slices/<N>/`. Use `openspec/changes/<change>/` when OpenSpec holds the change. Otherwise use `.factory/<ticket id>/`.
- Project settings are in `.factory/config.json`: `test_command`, `base_ref` (the reuse ref), `knowledge`. If `test_command` is missing, ask the user once and write it.
- Project limits are in `.factory/roles.json`. They add to the plugin table.
- Give each role the change dir, the slice number, the knowledge folder and the reuse ref if config names them.
- Set `PYTHONPATH` to the plugin `src` folder for every `python3 -m factory` call.

## Routes

| Route | Roles |
|---|---|
| Fast (bug) | tester (one regression test), builder |
| Fast (chore, refactor) | refactorer only |
| Standard | all steps below |

## Flow

1. `python3 -m factory event slice_start lead --ticket <id>`. Set the ticket status to `ready` if it is not.
2. For a slice with a screen, run `factory:ux` in mode card. **Gate:** the user approves the brief.
3. `factory:tester` writes the tests and the red run. Commit the tests. They are now locked.
4. `factory:builder` makes the tests pass. If it reports a wrong test, return to step 3 with the user.
5. Run `factory:reviewer` once, only if the slice touches permissions, personal data, admin, deletion or a new service route. It attacks as each real caller and writes `review-access.md`. Skip it for other slices.
6. If the first line of `review-access.md` is FAIL, run `python3 -m factory event review_fail reviewer --ticket <id>`, send the blocking findings to the builder and run the reviewer again. After 3 rounds, stop, run the retro and ask the user.
7. `factory:refactorer` cleans the slice. The tests must stay green. For a screen, run `factory:ux` in mode approve on the demo.
8. Set the ticket status to `built`. **Gate:** the user reads the diff and the result, then sets `done` or gives corrections. Write `<ticket id>-result.md` next to the ticket with the tests, the review verdict and the commits.
9. Never set `done` yourself. Set it only when the user says so.

## Retro

The retro does not run after each ticket. Run `factory:retro`, then `factory:proposer`, when one of these is true. Give both roles the output folder `.factory/retros/<epic id or ticket id>/` and the list of ticket ids:
- All stories of an epic are `done`.
- `python3 -m factory retro --ticket <id>` prints a trigger (3 FAIL rounds, 2 wall blocks or an open breach). Check it after each builder round and each wall block.
- The user asks.

Show `proposals.json`. The user sets each status. Run `factory:improver` for the approved items only.

## When to use OpenSpec

| Work | Path |
|---|---|
| Adds or changes behavior | OpenSpec first (`/opsx:propose`), then the ticket |
| Bug fix, refactor, chore | No OpenSpec. Use the Fast route. |
| One small behavior change | Skip OpenSpec. Use `.factory/<ticket id>/` |

## Rules

- A guard hook limits each role by `roles.json`. Read the block reason and adapt. Never work around it.
- A second check runs when a role ends. It compares the files with the state at the start. If a report has a BREACH part, stop and show it to the user before the next role.
- Run one role at a time in one working tree. The end check cannot tell two writers apart. Do not edit files while a role runs.
- Use the skills that exist: `/opsx:*`, `mattpocock-skills:tdd`, `ponytail:*`, `code-review`, `simplify`, `security-review`. Do not write new skills for what they cover.
- Evidence beats claims. Run the commands and read the output.
- Run on the Claude subscription. Never set an API key.
