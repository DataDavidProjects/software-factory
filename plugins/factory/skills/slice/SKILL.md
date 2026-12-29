---
name: slice
description: Build one ticket with the factory team (test, build, review, refactor). Takes a ticket id and stops at built. Use after /factory:plan.
---
Build one ticket. You are the orchestrator. You call the roles in order and stop at each human gate. Build one ticket at a time.

## Setup

- Input: a ticket id. The file is under `.factory/tickets/`. Read it first. Give it to every role except the tester, who gets only the brief.
- Refuse the ticket if an id in `after` is not `done`. Tell the user which one.
- If `hitl` is `true`, tell the user the step from the ticket part `Human step`. Ask if it must happen before the build. If yes, wait until the user confirms it. If no, ask for it again at the `built` gate.
- Slice files live in `<change dir>/slices/<N>/`. Use `openspec/changes/<change>/` when OpenSpec holds the change. Otherwise use `.factory/<ticket id>/`.
- Project settings are in `.factory/config.json`: `test_command`, `base_ref` (the reuse ref), `knowledge`, `skills` (role to skill names, given to each role by a hook). If `test_command` is missing, ask the user once and write it.
- Project limits are in `.factory/roles.json`. They add to the plugin table.
- Give each role the change dir, the slice number, the knowledge folder and the reuse ref if config names them.
- The plugin puts the `factory` command on the PATH. Run `factory retro` once before the first role. If it fails, stop and tell the user: the walls need it.

## Routes

The ticket names its `route`. The access review does not depend on the route.

| Route | Steps |
|---|---|
| `fast`, a bug | 1, 3 (one regression test; the ticket is the brief), 4, 6, 7, 8 |
| `fast`, a chore or refactor | 1, 5, 6, 7, 8 |
| `standard` | all |

## Flow

1. **Start.** If the working tree has uncommitted changes, stop and ask the user. For a new branch, run `factory drift`. If it lists commits, run `factory:sync` first. Record the current branch as the base. Create the branch `factory/<ticket id>`, or switch to it if it exists. Run `factory event slice_start lead --ticket <id>`.
2. **Brief.** `factory:planner` in mode slice writes `brief.md`. For a screen, run `factory:ux` in mode card too. **Gate:** show the user the scenarios, and each rule in `Practices` with its link. The user approves the brief.
3. **Tests.** `factory:tester` writes the tests and the red run. Commit the tests. They are now locked.
4. **Build.** `factory:builder` makes the tests pass. If it reports a wrong test, return to step 3 with the user.
5. **Refactor.** `factory:refactorer` cleans the slice. The tests must stay green. If it reports a broken practice, send it to the builder, then run the refactorer again. If it is still broken, show it at the `built` gate.
6. **Access review.** Read `git diff <base>...HEAD`. Run `factory:reviewer` if the diff touches permissions, personal data, admin, deletion or a new service route. This holds for every route, also for a one-line fix. If you are not sure, run it. It attacks as each real caller and writes `review-access.md`.
   - If the first line is FAIL, run `factory event review_fail reviewer --ticket <id>`. Send the blocking findings to the builder, then run the reviewer again. After 3 rounds, stop, run the retro and ask the user.
   - No role changes code after a PASS. If code changes, review it again.
7. **Built.** Run the tests. For a screen, run `factory:ux` in mode approve on the demo. Write `<ticket id>-result.md` next to the ticket: tests, review verdict or the reason for no review, and commits. Set the status to `built`. **Gate:** ask the user one question: set `done` and merge into the base, or give corrections. Never set `done` yourself. If the corrections are small and visible, make them as `factory:live` says, on this branch, then run `factory:sync`. Otherwise return to step 4.
8. **Close**, only after the user says done. Set the status to `done`. If the ticket was the last one of an OpenSpec change, archive the change (`/opsx:archive`). Run `factory synced`. Commit. Merge the branch into the base. If the merge has a conflict, abort it and ask the user. Never push.

## Retro

The retro does not run after each ticket. Run `factory:retro`, then `factory:proposer`, when one of these is true. Give both roles the output folder `.factory/retros/<epic id or ticket id>/` and the list of ticket ids:
- All stories of an epic are `done`.
- `factory retro --ticket <id>` prints a trigger (3 FAIL rounds, 2 wall blocks or an open breach). Check it after each builder round and each wall block.
- The user asks.

After the retro of a ticket, run `factory event retro_done lead --ticket <id>`. This resets the trigger.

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
