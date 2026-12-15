## Why

Milestone 1 of the software factory (`docs/vision.md`). Before any clever stage, a project needs a thin, working path from an approved plan to a gated ticket, run by Claude workers on a subscription through Orca. This is the walking skeleton every later change builds on.

## What Changes

- Add the factory as a Claude Code plugin in its own public marketplace repository: stage skills, role agents with a model each, hooks that enforce the gate, and a small `factory` command for the deterministic work.
- Define an ordered, configurable pipeline whose default is plan, tickets, build, gate, with a human gate after the plan and merge approval after the gate.
- Release the plugin through a pipeline (validate, tests, behavior evals, tag), let each project pin a version and upgrade on purpose with migrations, and register the marketplace through committed project settings, so the factory improves independently of the projects that use it.
- Keep run state as plain files in ICM stage folders, each with a `CONTEXT.md` contract and a `pass` or `fail` check.
- Define a ticket contract: small `.md` tickets with at most five acceptance criteria, owned files and dependencies, with overlap and cycle checks.
- Run the pipeline as an Orca task graph: a Claude model and effort per stage, one worktree per ticket, parallel and retry caps, failures reported honestly.
- Add a deterministic gate that runs the project's commands and an owned-files check.
- Record every dispatch and human decision; add `factory init` and `factory doctor`.
- Use Claude only; the agent port stays so others can be added later.

## Capabilities

### New Capabilities

- `factory-pipeline`: ordered stages, artifacts on disk, checks, the plan stage and gate, bounded stage context.
- `factory-ticket-contract`: ticket format, size cap, file ownership, dependency rules.
- `factory-orca-runner`: Orca task graph, models, worktrees, caps, failures, merge approval.
- `factory-gate`: deterministic gate commands and the owned-files check.
- `factory-project-install`: init, configuration, agent port, doctor, plugin.
- `factory-run-record`: dispatch and decision records and the run report.

### Modified Capabilities

None.

## Impact

- New public repository `software-factory`, separate from any project; Python 3.12 run through `uv`, strict typing, ports and adapters, prompts in YAML. Nothing private (paths, names, emails, secrets) may enter it.
- Depends on the `orca`, `openspec`, `git` and `claude` CLIs, each behind a port and verified against the real CLI.
- Adds `factory.yaml` and `.factory/` to adopting projects.
- Spends subscription limits; parallelism and retries are capped.
- Depends on milestone 0 having proved the subscription premise and decided what to copy from reference factories.
