## Why

Milestone 2 of the software factory (`docs/vision.md`). Before any clever stage, a project needs a thin, working path from an approved plan to a gated ticket, run by Claude workers on the owner's subscription (never an API key) with nothing installed beyond the `claude` CLI. This is the thin walking skeleton; the system grows from it in small steps (`add-factory-hardening` next).

## What Changes

- Build on the plugin shell from `add-factory-plugin`: add the stage skills, the role agents, the hooks that enforce the gate and the `factory` commands for the deterministic work.
- Define an ordered, configurable pipeline whose default is plan, tickets, build, gate, with a human gate after the plan and merge approval after the gate.
- Keep run state as plain files in ICM stage folders, each with a `CONTEXT.md` contract and a `pass` or `fail` check.
- Define a ticket contract: small `.md` tickets with at most five acceptance criteria, owned files and dependencies, with overlap and cycle checks.
- Run the pipeline as a task graph on a runner port (one adapter for now: Claude Code subagents, with the graph, gates and worktree handling supplied by the factory): subscription only, Opus for thinking stages, Sonnet and Haiku for execution with escalation, a model and effort per stage, one worktree per ticket, parallel and retry caps, failures reported honestly.
- Add a deterministic gate that runs the project's commands and an owned-files check.
- Record every dispatch and human decision; add `factory init` and `factory doctor`.
- Use Claude only; the agent port stays so others can be added later.
- Define each stage's worker as a role profile (model, effort, skills, context) with defaults, so specialised skills and context can be added per role later without changing the pipeline.
- Add a table of two configured loop guards (repeat failure, circuit breaker); every guard ends in an escalated, paused or stopped state with a record, and nothing retries silently.

## Capabilities

### New Capabilities

- `factory-pipeline`: ordered stages, artifacts on disk, checks, the plan stage and gate, bounded stage context.
- `factory-ticket-contract`: ticket format, size cap, file ownership, dependency rules.
- `factory-runner`: subscription-only rule, runner port with the subagent adapter, shared contract suite, model policy, worktrees, caps, failures, merge approval.
- `factory-gate`: deterministic gate commands and the owned-files check.
- `factory-project-install`: init, configuration, role profiles, agent port, doctor, plugin.
- `factory-run-record`: dispatch, decision and limit-pause records and the run report.
- `factory-loop-guard`: configured guards against repeating failures and runaway runs (more guards in `add-factory-hardening`).

### Modified Capabilities

None.

## Impact

- Adds a `guards` section and per-stage `skills` and `context` lists to `factory.yaml`; no new runtime dependency.
- Python 3.12 run through `uv`, strict typing, ports and adapters, prompts in YAML. 
- Depends on the `openspec`, `git` and `claude` CLIs, each behind a port and verified against the real CLI. No other tool is required.
- Adds `factory.yaml` and `.factory/` to adopting projects.
- Spends subscription limits; parallelism and retries are capped.
- Depends on `add-factory-plugin` (milestone 1) and on milestone 0 having proved the subscription premise and decided what to copy from reference factories.
