## Context

Milestone 1 of the software factory (see `docs/vision.md`). It builds the walking skeleton: a project can install the factory, state a plan, have it approved, cut small tickets, build each in its own worktree on a Claude model through Orca, and pass a deterministic gate. Later milestones add tests and review, discovery, value and feedback.

Facts that shape it:

- **Orca already orchestrates workers.** Its CLI starts a supervised worker with `--agent`, `--model`, `--effort`, `--worktree new-child`, `--deps` for a task graph, `--retry-of` and `--keep-open`, and supports ask and reply messages for decision gates. The factory builds the graph and reads results; it has no scheduler of its own.
- **A worker is a logged-in `claude` session.** Orca's account list shows the system default login, and `claude auth status` reports a `claude.ai` login with no API key in the shell. That the workers consume the subscription and not an API key is still to be proven by one test worker (milestone 0).
- **The owner's design notes point the same way** (unreviewed assumptions): a fixed workflow beats a free agent for a known process; define the factory in code; give each worker only its slice of context.

## Goals / Non-Goals

**Goals:** one installable package for any repository; Claude models per stage from configuration; parallel build workers that cannot collide on files; run state a person can read by opening folders; every dispatch recorded.

**Non-Goals:** a hosted service or UI; API-key billing paths; merging, pushing or deploying without a person; Codex or other agents (the port stays); the interview, confidence, tests, review, value and feedback stages (later milestones).

## Decisions

### D1. A workflow, not an autonomous agent

The pipeline is a fixed sequence of stages with checks between them. The only dynamic part is the build swarm, where an orchestrator-worker pattern fans tickets out. Stages never decide the next stage.

*Alternative rejected:* a free-running lead agent that decides what to do next. It is harder to predict, test and cap in cost.

### D2. Hexagonal layout with Orca as one adapter

```
domain/        Stage, Ticket, Verdict, RunState, rules (pure)
ports/         Orchestrator, Agent, Vcs, SpecTool, Tracker, RunStore, Clock
adapters/      orca_cli, claude_agent, git_cli, openspec_cli,
               file_tracker, jira_tracker, json_run_store
application/   plan, tickets, tests, build, gate, review use cases
cli/           `bin/factory` commands: init, doctor, upgrade, check, gate, run, status, retry, approve
wiring.py      the only module that knows concrete adapters
prompts/       one YAML file per stage prompt, loaded by one typed loader
```

Every `if`, `for` and `try` lives in its own small named function. Validators loop over a table of named rule functions, not a chain of `if` statements.

### D0. Compose first, write glue only

The factory's own code is limited to what no reused piece provides: the ticket contract and its checks, the graph builder for Orca, the gate, the verdict handling and the run record. Any stage rule that an installed skill already holds is referenced, not copied.

### D3. State is files, with a check per stage

```
.factory/<change-id>/
  00_wish/        wish.md, interview.md, brief.md, check.md
  01_plan/        design-thinking.md, check.md   (OpenSpec change lives in openspec/changes/)
  02_confidence/  assumptions.md, spikes/, result.md, check.md
  03_tickets/     T-001.md ..., check.md
  04_tests/       T-001.feature, ux.md, check.md
  05_build/       T-001/ result.md, check.md
  06_gate/        T-001/ gate.json
  07_review/      T-001/ verdict.json
  08_value/       claims.md, skeptic.md, value.md, check.md
  run.json        status, stage pointers, caps
```

`check.md` starts with `pass` or `fail: <reason>`. A fail stops the run at that stage. Status is derived from what exists on disk, never from memory.

**ICM contract per stage.** Each stage folder also holds a `CONTEXT.md` copied from the ICM stage template: one job, exact input paths split into working and reference, a "Do NOT load" line, a short numbered process, outputs and the check. Shared rules live in `_shared/` and stage rules in `references/`, apart from the per-run `output/`. The project's `AGENTS.md` stays under about 60 lines and only routes. A worker loads its stage contract, its references and its inputs, which the method keeps under about 8,000 tokens. The ICM `links.py` runs as part of the gate so a renamed file cannot silently break a contract.

### D4. Ticket contract carries the safety

A ticket names its acceptance criteria, the files it owns, its dependencies and its test references. The planner check rejects overlapping ownership between tickets that can run in parallel, and rejects dependency cycles. A build worker gets only its ticket, its spec slice and its tests.

### D6. Configuration in layers

Defaults ship with the package. A project's `factory.yaml` overrides stage by stage (version 1 supports `agent: claude` only):

```yaml
stages:
  plan:    { agent: claude, model: opus,   effort: high }
  tickets: { agent: claude, model: sonnet, effort: medium }
  tests:   { agent: claude, model: sonnet, effort: medium }
  build:   { agent: claude, model: haiku,  effort: low, parallel: 3, retries: 2 }
  review:  { agent: claude, model: opus,   effort: high }
  retro:   { agent: claude, model: sonnet, effort: medium }
gates:
  commands: [ "make check" ]
limits:
  max_parallel_workers: 3
```

The file holds aliases (`opus`, `sonnet`, `haiku`), and the agent adapter resolves an alias to the provider's model id.

### D7. Prompts are data

Each stage prompt is a YAML file with placeholders for the ticket, the spec slice and the contract. It names the installed skill to follow (for example the TDD skill for build) and holds only what is specific to the factory. Source text from specs, tickets and repositories is untrusted input. Prompts say so, and application checks, not prompt text, enforce limits.

### D8. The factory is a plugin

One repository is both the marketplace and the plugin. The plugin is the distribution unit; there is no separate tool install.

```
.claude-plugin/marketplace.json
plugins/factory/
  .claude-plugin/plugin.json     name, version, engines
  skills/        one thin skill per stage
  agents/        planner (opus), ticketer and tester (sonnet), builder (haiku), reviewer (opus)
  hooks/hooks.json               TaskCompleted and SubagentStop run the gate
  bin/factory                    deterministic commands: init, doctor, upgrade, check, gate
  prompts/ templates/ migrations/
```

| Part | Role | Why |
|---|---|---|
| Skills | steer a stage and call `factory` | stage know-how stays in installed skills |
| Agents | carry the model, tools and turn cap in frontmatter | one place to change a model |
| Hooks | block a "done" claim until `factory gate` passes | enforcement in code, not in a prompt |
| `bin/factory` | parse tickets, check the graph, run gates, write the run record | deterministic and unit-tested |

`bin/factory` is Python run through `uv run --script` with its dependencies declared inline, so no second install step exists. `factory doctor` reports a missing `uv`. Plugin-shipped agents ignore their own `hooks`, `permissionMode` and `mcpServers`, so hooks live at plugin level and permissions are set by the runner. Workers never run with `--bare`, which skips hooks.

`factory init` writes `factory.yaml` and `.factory/`, adds one pointer line to the project's `AGENTS.md`, and writes the marketplace registration into `.claude/settings.json`.

### D8a. Distribution, versions and upgrades

| Layer | Lives in | Changes by |
|---|---|---|
| Factory code, prompts, skills, agents, hooks | the plugin | releases (tag `factory--vX.Y.Z`) |
| Project configuration | `factory.yaml` in each repo | the project's owners; carries a schema version and an accepted factory version range |
| Project state | `.factory/` in each repo | runs; migrated by `factory upgrade` |
| Cross-project lessons | `${CLAUDE_PLUGIN_DATA}` | the feedback loop; survives plugin updates |

- **Install for a teammate:** a committed `extraKnownMarketplaces` and `enabledPlugins` in `.claude/settings.json` registers the marketplace after the folder is trusted. The plugin itself still needs one `claude plugin install factory@<marketplace> --scope project` per clone, which `factory init` prints and the first-session hook reminds. Fully automatic install needs managed settings and is not required.
- **Versions:** `version` in `plugin.json` is the single source. A project pins a tag or commit `sha`. Updates reach a project only when it moves its pin.
- **Channels:** two marketplaces from the same repository, `stable` and `latest`. The owner's own projects follow `latest` to dogfood a change before it is promoted.
- **Rollback:** move the pin back to the previous `sha`. The docs name no rollback command, so this is verified in M0.
- **Migrations:** the docs name no migration hook. A `SessionStart` hook compares `.factory/schema_version` with the plugin's schema and tells the person to run `factory upgrade`, which shows the diff, asks, applies versioned migrations and never touches project source.
- **Compatibility:** `engines` pins the minimum Claude Code version, and `factory doctor` reports a mismatch.
- **Link to the feedback loop:** in milestone 5 an approved improvement ships as a release, so the regression gate and the release pipeline are the same gate.

### D8b. Release quality pipeline

| Layer | Tool | Blocks the release when |
|---|---|---|
| Structure | `claude plugin validate --strict` | any warning |
| Code | mypy strict, Ruff, pytest; hook scripts tested with JSON on stdin | any failure |
| Specs | `openspec validate --strict` on every change | any failure |
| Behavior | `claude plugin eval` with `--threshold`, `--max-cost-usd`, `--json` | score below threshold or partial run |
| Versions | one file lists every version field; a bump script and a drift audit; a test fails on drift | fields disagree |

Evals call real models, so each run has a cost cap. The docs show no hook grader, so hook behavior is tested through its effects on files. Releases are tagged; GitHub Releases hold the changelog; only the release tooling writes versions.

### D8c. "Done" is enforced in code

A `TaskCompleted` and a `SubagentStop` hook call `factory gate`, which re-runs the project's commands itself in a fresh process and checks the owned files. It never trusts the agent's report. A failing gate returns the block decision with the reason. The exact blocking contract of `SubagentStop` differs between doc pages, so it is tested in M0 and the JSON `decision: block` form is used.

### D8d. Runner port with three adapters

| Adapter | Use | Status |
|---|---|---|
| Subagents in one session | default; same subscription; hooks apply | build first |
| `claude --bg` background sessions | worktrees by default; poll with `claude agents --json` | M0 spike |
| Orca workers | visible, parallel, task graph, decision gates | M0 spike; the adapter in group 5 |

Agent Teams is experimental, shares one checkout, inherits the lead's bypass mode and cannot resume, so it is out of scope for version 1. M0 measures the three adapters on speed, rate-limit use and visibility, and the result picks the default.

### D8e. Security

Plugin hooks, scripts and MCP servers run outside the sandbox, so `bin/factory` stays small, reviewed and tested. Workers do not run in bypass mode by default: they run in `auto` or `acceptEdits` with an allowlist, one worktree per ticket and the owned-files check. M0 tests whether that is workable. The repository is public, so a check in the release pipeline fails on any absolute home path, email address or secret pattern, and no run data or project name is ever committed.

## Risks / Trade-offs

- **Rate limits:** a swarm can use up a subscription window. Mitigation: a hard `max_parallel_workers`, retry caps and a token estimate printed before a run.
- **Orca is a moving dependency:** flags can change. Mitigation: one adapter and an adapter test against the installed CLI.
- **Version drift across projects:** pinned ranges and deliberate upgrades; `factory doctor` reports drift.
- **Public repository:** anything committed is published. Mitigation: the hygiene check in the release pipeline, and no remote is created or pushed without the owner's approval.
- **Repo auto-install is partial:** the plugin needs one install command per clone. Mitigation: `factory init` prints it and a session hook reminds; not a blocker.
- **Hooks run outside the sandbox:** mitigation: a small, tested `bin/factory`.
- **Evals cost money and are model-dependent:** mitigation: cost cap, threshold with a margin, and structure tests that cost nothing.
- **Billing unproven:** milestone 0 verifies it; the project stops if workers bill an API key.
- **Haiku may be too weak for some tickets:** per-ticket model override and escalation, not a global change.
- **Worker permissions:** `auto` or `acceptEdits` with an allowlist, one worktree per ticket, the owned-files check, and no push or merge rights in worker prompts.

## Migration Plan

New repository, no migration. Adopt in one project first. Rollback is deleting `factory.yaml` and `.factory/`.

## Open Questions

- Whether Orca exposes tokens or cost per worker. If not, only wall time and retry counts are recorded.
- Whether tickets should also be mirrored to Jira or Linear by default, or only on request.
- Whether `uv` is acceptable as a prerequisite, or the core must be stdlib-only with no YAML dependency.
- Which of the three runner adapters becomes the default after M0.
- The license of the public repository (owner's decision; Apache-2.0 or MIT proposed).
