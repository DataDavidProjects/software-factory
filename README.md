# software-factory

A Claude Code plugin that works like a small dev team. Each role is a subagent. One guard hook keeps each role inside its limits. It runs on a Claude subscription and needs no API key.

## Flow

```
idea ─► /factory:plan ─► ticket ─► /factory:slice ─► built ─► you set done
        (Fast, Standard   (.factory/   tester ► builder ► refactorer         │
         or Full route)    tickets)    ► access review (when needed)        │
                                                                            ▼
        improver ◄─ you approve ◄─ proposer ◄─ retro (per epic or on a trigger)
```

Plan with `/factory:plan`. Build with `/factory:slice <ticket id>`. A build stops at `built`. Only you set `done`. The retro runs when an epic ends, after 3 FAIL rounds, after 2 wall blocks or breaches on one ticket, or when you ask. See `docs/process.md` for the diagrams.

## What is inside

| Part | File |
|---|---|
| Nine roles (planner, ux, tester, builder, reviewer, refactorer, retro, proposer, improver) | `plugins/factory/agents/*.md` |
| Role limits (write, read and shell rules) | `plugins/factory/roles.json`, override in `.factory/roles.json` |
| Guard hook (checks each call) and end check (compares files when a role ends) | `plugins/factory/src/factory/` |
| Lessons per role, given at each start | `.factory/lessons/<role>.md` |
| Project skills per role, given at each start | `skills` in `.factory/config.json` |
| Retros | `.factory/retros/<id>/` |
| Event log, real tokens per role, retro digest | `.factory/events.jsonl`, `factory retro` |
| Project settings | `.factory/config.json` (`test_command`, `base_ref`, `knowledge`, `skills`) |
| Skills | `plugins/factory/skills/plan/SKILL.md`, `plugins/factory/skills/slice/SKILL.md` |
| Tickets | `.factory/tickets/epic-<name>/story-<name>.md` (status `backlog`, `ready`, `built`, `done`) |

## What it reuses

Specs: OpenSpec (`/opsx:*`). Tests: `mattpocock-skills:tdd`. Build: `ponytail:ponytail`. Review: `ponytail:ponytail-review`, `code-review`, `security-review`. Cleanup: `simplify`. The factory writes no skill for what these cover.

## When to use OpenSpec

Use it when a spec scenario is the contract: work that adds or changes behavior. Skip it for bug fixes, refactors and chores.

## Test

`uv run pytest`. Python 3.10 or later, standard library only. `plugins/factory/bin/factory` finds a good version. If it finds none, the factory roles are blocked.

License: Apache-2.0. The pattern comes from the `dimora` project.

## Next

1. Plan one real ticket with `/factory:plan`, then run it with `/factory:slice`. Record the block counts and what you corrected.
2. Run the retro. Check that each proposal cites evidence.
3. From the retro, decide what to add back (evals, stacks, signals). Open an OpenSpec change for each addition that has a spec scenario.
