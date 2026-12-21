---
name: slice
description: Run one vertical slice through the factory team: plan, test, build, review, refactor, then retro. Use for work that adds or changes behavior and that a real team would run through a normal flow.
---
Run one slice of a change. You are the lead. You call the roles in order and you stop at each human gate.

## Choose the path

| Work | Path |
|---|---|
| Adds or changes behavior for users or other systems | OpenSpec first: `/opsx:propose`, then slices under `openspec/changes/<change>/slices/<N>/` |
| Bug fix, refactor, chore, one-file change | Skip OpenSpec. Do not use this skill. Edit directly. |
| Small behavior change, one scenario | Skip OpenSpec. Slices live under `.factory/<change>/slices/<N>/` |

Use OpenSpec only when a spec scenario is the contract. Do not write a spec for work that has no new behavior.

## Flow

1. `python3 -m factory event slice_start lead` (set `PYTHONPATH` to the plugin `src` folder).
2. `factory:planner` writes `brief.md`. **Human gate:** the user reads the brief and approves.
3. `factory:tester` writes the tests and the red run. Commit the tests. They are now locked.
4. `factory:builder` makes the tests pass. If it reports a wrong test, return to step 3 with the user.
5. Run `factory:reviewer` three times, ids `a`, `b` and `c`, on different models. Never share a verdict between them. A round passes only when all three say PASS and no `security_veto` is true.
6. On FAIL, send the findings to the builder and run a new round. After 3 rounds, stop and ask the user.
7. `factory:refactorer` cleans the slice. The tests must stay green.
8. **Human gate:** the user says "solid" or gives corrections.
9. After "solid", run `factory:retro`. Show its `proposals.json` to the user. Apply nothing without the user's decision.

## Rules

- A role works inside the limits of `roles.json`. A guard hook blocks the rest. A project can override roles in `.factory/roles.json`.
- Use the skills that exist: `/opsx:*` for specs, `mattpocock-skills:tdd`, `ponytail:*`, `code-review`, `simplify`, `security-review`. Do not write new skills for what they cover.
- Evidence beats claims. Run the commands and read the output.
- Run on the Claude subscription. Never set an API key.
