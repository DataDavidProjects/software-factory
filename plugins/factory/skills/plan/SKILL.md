---
name: plan
description: Turn an idea, a bug or a chore into tickets of the right size. Picks the Fast, Standard or Full route, writes a brief, PRD, outline and story files, and stops at the outline gate. Use before /factory:slice.
---
Plan the work. You are the orchestrator. Use the `factory:planner` role and stop at the human gate.

## Skills map

Do this once per project, only when `.factory/config.json` has no `skills` key.

1. Look at the stack (manifest and folders). Look at the skills in `.claude/skills/` and at the installed skills that you can see.
2. Propose a map from role to skills, with one reason per skill. Give at most three skills to a role. Use only skills that exist, with their exact names.
3. Do not list a skill that the role file already names. Do not list the improver: it has no Skill tool.
4. **Gate:** the user approves or changes the map. Then write it and keep the other keys. If no skill fits, or the user wants none, write `"skills": {}`.

```json
{"skills": {"ux": ["<skill>"], "builder": ["<skill>", "<plugin>:<skill>"]}}
```

A hook gives each role its list at each start. If a type of work has no skill, tell the user. Do not write a new skill or a new agent here.

## Size the work

State the route and the reason first. The user can override it.

| Route | Use for | Planner output |
|---|---|---|
| Fast | bug with a known cause, chore, refactor | one story file |
| Standard | one clear feature | one story file, plus an OpenSpec change if behavior changes |
| Full | unclear work or many parts | brief, PRD, outline, then stories for the next epic |

## Full route

1. `factory:planner` in mode clarify writes `.factory/docs/brief.md`. Show the open questions to the user.
2. `factory:planner` in mode plan writes `prd.md` and `outline.md`.
3. **Gate:** the user approves the outline. Write no story file before this.
4. `factory:planner` in mode plan writes stories for the first epic only.
5. Plan the next epic only when the user asks, or when all stories of the current epic are `done`.

## Standard and Fast route

1. `factory:planner` in mode plan writes one story file. No gate.
2. A Standard change that adds or changes behavior links an OpenSpec change (`/opsx:propose`). A Fast ticket never does.

## Ticket template

Path: `.factory/tickets/epic-<name>/story-<name>.md`. A ticket without an epic goes in `.factory/tickets/`.

```markdown
---
id: story-<name>
status: ready
route: standard
hitl: false
after: []
---
# <one capability a person can check>

## Requirements
## Out of scope
## Done when
## Human step
```

- `status`: `backlog`, `ready`, `built` or `done`. The planner writes `backlog` or `ready`.
- `route`: `fast` or `standard`. A story of the Full route is `standard`.
- `hitl: true` means a person does a step outside code. Describe it in `Human step`. Remove that part when `hitl` is `false`.
- `after` lists ticket ids that must be `done` first.

## Rules

- Use OpenSpec only when a scenario is the contract. Skip it for bugs, refactors and chores.
- Do not write code or tests in this skill.
- Run on the Claude subscription. Never set an API key.
