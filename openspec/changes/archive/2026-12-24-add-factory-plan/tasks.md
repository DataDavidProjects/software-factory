# Tasks

## 1. Planner modes and plan skill

- [x] 1.1 Add modes `clarify` and `plan` to `plugins/factory/agents/planner.md`. Write to `.factory/docs/` and `.factory/tickets/`. Forbid the values `built` and `done`.
- [x] 1.2 Create `plugins/factory/skills/plan/SKILL.md`: size the work, state the route, run the planner, stop at the outline gate on the Full route.
- [x] 1.3 Add a ticket template to the skill: front matter with `id`, `status`, `hitl`, `after`, then requirements, out of scope and done criteria.

## 2. Slice takes a ticket

- [x] 2.1 Change `plugins/factory/skills/slice/SKILL.md`: take a ticket id, refuse a ticket whose `after` is not `done`, set `built` at the end and ask the user for `done`.
- [x] 2.2 Add the Fast route: tester for one regression test, then builder. Add the chore route: refactorer only.
- [x] 2.3 Remove the retro from the end of the slice flow.

## 3. Retro per epic and triggers

- [x] 3.1 Let `python3 -m factory event` accept a ticket id and log it on `slice_start`.
- [x] 3.2 Make `python3 -m factory retro` print wall blocks and FAIL rounds for one ticket.
- [x] 3.3 Add the triggers to the slice skill: stop and run the retro at 3 FAIL rounds or 2 wall blocks.
- [x] 3.4 Add the epic-end retro to the skill: run it when all stories of an epic are `done`.

## 4. Tests

- [x] 4.1 Test the per-ticket count of wall blocks and FAIL rounds in `retro.py` with a real event file.
- [x] 4.2 Test that the event CLI logs the ticket id.
- [x] 4.3 Test that the guard lets the planner write `.factory/tickets/` and blocks the builder there.

## 5. Docs

- [x] 5.1 Update `docs/process.md`: Fast route roles and the `.factory/docs/` paths.
- [x] 5.2 Update `README.md`: the flow, the new skill and the retro rule.
- [x] 5.3 Run `ruff`, `mypy`, `pytest`, `openspec validate --all --strict` and `claude plugin validate plugins/factory --strict`.
