# Proposal

## Why

The factory runs a slice well but starts too late. A person must write the brief and the plan by hand, and the retro runs after every slice. `docs/process.md` describes a lighter flow: the ticket is the spec, size picks the route, and the retro runs per epic.

## What Changes

- Add planner modes `clarify` and `plan`. The planner writes a brief, a PRD, an epic outline and stories.
- Add the skill `/factory:plan`. It sizes the work into a Fast, Standard or Full route.
- Add ticket files in `.factory/tickets/` with a status, `hitl` and `after`.
- `/factory:slice` takes a ticket id and stops at `built`. Only a person sets `done`.
- The retro runs per epic, or when a trigger fires: three FAIL rounds, two wall blocks on one ticket, or a person asks.
- Add no init skill, no intake skill and no new role.
- **BREAKING**: the retro no longer runs after each slice.

## Capabilities

### New Capabilities
- `factory-planning`: sizing, routes, planner modes, the ticket tree and its statuses, and the retro triggers.

### Modified Capabilities
- `factory-team`: the gates change. The slice stops at `built` and the retro no longer follows each slice.

## Impact

- `plugins/factory/agents/planner.md`, `plugins/factory/skills/plan/SKILL.md` (new), `plugins/factory/skills/slice/SKILL.md`.
- `plugins/factory/src/factory/retro.py` and `cli.py`: a ticket id on events and a wall-block count per ticket.
- `docs/process.md` and `README.md`.
- No change to `roles.json`: the planner already writes under `.factory/`.
