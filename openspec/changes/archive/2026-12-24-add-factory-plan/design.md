# Design

## Context

The factory has nine roles, one guard hook and one skill, `/factory:slice`. See `docs/process.md` for the target flow and `docs/process.bpmn` for the diagram. BMAD-METHOD v7 gave the ideas: the ticket is the spec, size picks the route and plan just in time.

## Goals / Non-Goals

**Goals:**
- Add the front half of the flow with the fewest new parts.
- Keep a person at three gates: outline (Full only), done, proposals.

**Non-Goals:**
- No new role, no init skill, no intake skill.
- No GitHub or Linear ticket source. A folder is the only store.
- No change to `roles.json`.

## Decisions

1. **The planner gets modes.** `slice` (today), `clarify` and `plan`. The ux role already uses modes, so the pattern exists. A new role would need new wall rules.
2. **Brief and PRD live in `.factory/docs/`.** The planner may write under `.factory/` already. A `docs/` path would need a new `roles.json` rule.
3. **Ticket format is Markdown with front matter.** Keys: `id`, `status`, `hitl`, `after`. Status values: `backlog`, `ready`, `built`, `done`. Folder: `.factory/tickets/epic-<name>/`.
4. **Only the orchestrator and the user write `built` and `done`.** The planner role file forbids both values. The builder cannot write `.factory/` at all.
5. **Fast route uses the tester and the builder.** The builder cannot edit tests, so a bug fix needs the tester for one regression test. A chore with no behavior change uses the refactorer only. `docs/process.md` said "builder"; this change corrects it.
6. **Retro triggers are counted from the event log.** `slice_start` carries the ticket id. The digest counts wall blocks and FAIL rounds since that event. The skill reads the digest after each round.
7. **OpenSpec stays optional.** A Standard or Full ticket links an OpenSpec change only when a scenario is the contract.

## Risks / Trade-offs

- The soft rule "the planner does not write `done`" is a prompt rule, not a wall. A later change can add a guard rule if the log shows a violation.
- The route choice is a judgment call. A wrong Fast pick skips the planner. The user sees the route first and can override it.
- Nothing has run on a real ticket. The first real run may change the ticket format.
