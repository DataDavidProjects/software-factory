# software-factory

A Claude Code plugin that works like a small dev team. Each role is a subagent. One guard hook keeps each role inside its limits. It runs on a Claude subscription and needs no API key.

## Flow

```
planner ─► tester ─► builder ─► reviewer a/b/c ─► refactorer ─► "solid" ─► retro
brief      red run   green      mutation audit    no bloat       (user)    proposals.json
```

Run it with the skill `/factory:slice`.

## What is inside

| Part | File |
|---|---|
| Six roles | `plugins/factory/agents/*.md` |
| Role limits (write, read and shell rules) | `plugins/factory/roles.json`, override in `.factory/roles.json` |
| Guard hook (exit 2 blocks) | `plugins/factory/src/factory/` |
| Event log and retro digest | `.factory/events.jsonl`, `python3 -m factory retro` |
| Flow | `plugins/factory/skills/slice/SKILL.md` |

## What it reuses

Specs: OpenSpec (`/opsx:*`). Tests: `mattpocock-skills:tdd`. Build: `ponytail:ponytail`. Review: `ponytail:ponytail-review`, `code-review`, `security-review`. Cleanup: `simplify`. The factory writes no skill for what these cover.

## When to use OpenSpec

Use it when a spec scenario is the contract: work that adds or changes behavior. Skip it for bug fixes, refactors and chores.

## Test

`uv run pytest`. Python 3.10 or later, standard library only.

License: Apache-2.0. The pattern comes from the `dimora` project.

## Next

1. Run one real slice with `/factory:slice`. Record the block counts and what you corrected.
2. Run the retro. Check that each proposal cites evidence.
3. From the retro, decide what to add back (evals, stacks, signals). Open an OpenSpec change for each addition that has a spec scenario.
