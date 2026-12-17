## Why

Professional software factories do not ship slop because the owner's engineering opinions reach every agent and are enforced by code, not because the model is smart. The research behind this change says the same four things (sources in `design.md`):

- Unattended models do not keep a code base healthy. The best model scores about 16% on Slop Code Bench, and the owner's opinions are the part nobody can buy.
- Context reaches agents through the repository itself: lint rules, `AGENTS.md`, architecture decision records. Verification is the binding constraint, so "back pressure" (lint, types, tests, review) matters more than a better prompt.
- Anthropic's multi-agent work warns that every delegated agent needs a defined objective, output format, tool guidance and boundary, costs many more tokens, and may do no better than one well-prompted agent. A specialist must therefore earn its place by measurement.
- The owner already keeps best practices per technology in a second brain (`Wiki/Programming/Python`, `Next.js`, `React Best Practices`, `Terraform`, `Standards/Architecture`).

Today the factory has one generic build worker. It does not know which stack a repository follows, and the roadmap lists "specialised roles" as not yet specified. This change states the stack and gives each stack its own dev agent, fed from a configurable knowledge folder and checked by the stack's own gate commands.

## What Changes

- Add a `knowledge` block to `factory.yaml`: the root folder of the practices source. It is a parameter (config, then `FACTORY_KNOWLEDGE_ROOT`, then `--knowledge-root`), never a path in code. It is a local path only. It points to the second brain in the owner's file, and any folder of markdown files works.
- Add a `components` block: reusable technology units, each with a kind (language, framework, library, tool, architecture, infrastructure or data) and its practice pages. Python is a component, not a stack.
- Add a `stacks` block: a stack is a named combination of components, for example Python, FastAPI and the hexagonal pattern for a service. A stack names the files it owns, its gate commands, and optional overrides of model, effort and skills for its dev agent.
- Add a `stack` field to the ticket. When absent, the stack is derived from the ticket's owned files. A ticket that spans two stacks, or matches none when stacks are declared, fails the ticket check.
- Add a stack dev agent: the build role profile plus the stack's overrides. The worker prompt (YAML) follows the five parts of a reliable skill: job, toolbox, rules, check, feedback. The worker gets an index of practice pages and reads the files it needs; the full text is not pasted into the prompt.
- Snapshot the selected practice pages into the run folder with a manifest (source path, page, hash). The run is reproducible, and the worker reads only local files.
- Union the stack's gate commands with the global gate. Practice rules that can be code become lint or type rules in the stack gate; prose is the fallback.
- Add a stack comparison from run records: tickets built by the stack agent against tickets built by the generic agent, measured by first-pass rate, retries, escalations and tokens. It needs no model call beyond the builds themselves.
- Add a rule from data: a stack agent stays off by default until enough real tickets show a gain and the owner signs off.

## Capabilities

### New Capabilities

- `factory-stacks`: knowledge root, components, stack declaration, practice snapshot, stack selection, stack dev agent.
- `factory-stack-evals`: generic-versus-stack comparison from run records and the enable rule.

### Modified Capabilities

- `factory-ticket-contract`: gains the `stack` field and the stack-selection rules.
- `factory-gate`: gains the stack gate union.
- `factory-project-install`: gains the `knowledge` and `stacks` blocks and their doctor checks.

## Impact

- Depends on `add-factory-core` (archived) and on `add-factory-evals` (the run-record reader and `factory eval from-runs`). Archive evals first.
- Adds config keys and one ticket field, with a schema migration (schema 3) that adds both as optional and changes nothing for a project that declares no stacks.
- Reads a folder outside the repository. The path is validated, read only, and recorded in the run manifest. Nothing in the knowledge folder is ever written.
- Costs tokens: practice pages add context. The design caps pages per ticket and the run records measure the cost.
