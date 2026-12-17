## Context

Milestone 2 of the software factory (see `docs/vision.md`). It builds on the plugin shell from `add-factory-plugin` (milestone 1) and delivers the walking skeleton, watchable and loop-safe: a project can install the factory, state a plan, have it approved, cut small tickets, build each in its own worktree on a Claude model through a runner port (the subagent baseline), and pass a deterministic gate. It also records every dispatch and decision and stops two kinds of loop that a retry cap does not catch. The next change, `add-factory-hardening`, adds optional runners, a live status and the remaining guards; later milestones add tests and review, discovery, value and feedback.

Facts that shape it:

- **Subscription only, no API.** Every worker is a Claude Code session on the owner's subscription login. The runner in this change is Claude Code subagents, which need only the `claude` CLI; the factory supplies the task graph, decision gates and worktree handling itself. Optional runners such as Orca come in `add-factory-hardening`.
- **A worker is a logged-in `claude` session.** `claude auth status` reports a `claude.ai` login with no API key in the shell. M0.2 confirms once from the usage page that runs consume subscription limits, and a guard refuses to start any run when an API key variable is present.
- **The owner's design notes point the same way** (unreviewed assumptions): a fixed workflow beats a free agent for a known process; define the factory in code; give each worker only its slice of context.

## Goals / Non-Goals

**Goals:** one installable package for any repository; Claude models per stage from configuration; parallel build workers that cannot collide on files; run state a person can read by opening folders; every dispatch recorded; run state a person can read from files; a failed run ends in an escalated, paused or stopped state with a record.

**Non-Goals:** a hosted service or UI; API-key billing paths; merging, pushing or deploying without a person; Codex or other agents (the port stays); the interview, confidence, tests, review, value and feedback stages (later milestones).

## Decisions

### D1. A workflow, not an autonomous agent

The pipeline is a fixed sequence of stages with checks between them. The only dynamic part is the build swarm, where an orchestrator-worker pattern fans tickets out. Stages never decide the next stage.

*Alternative rejected:* a free-running lead agent that decides what to do next. It is harder to predict, test and cap in cost.

### D2. Hexagonal layout with the runner as a port

```
domain/        Stage, Ticket, Verdict, RunState, rules (pure)
ports/         Runner, Agent, Vcs, SpecTool, Tracker, RunStore, Clock
adapters/      subagent_runner, claude_agent, git_cli, openspec_cli,
               file_tracker, jira_tracker, json_run_store
application/   plan, tickets, tests, build, gate, review use cases
cli/           `bin/factory` commands: init, doctor, check, gate, run, status, retry, approve (the plugin shell is `add-factory-plugin`)
wiring.py      the only module that knows concrete adapters
prompts/       one YAML file per stage prompt, loaded by one typed loader
```

Every `if`, `for` and `try` lives in its own small named function. Validators loop over a table of named rule functions, not a chain of `if` statements.

### D3. Compose first, write glue only

The factory's own code is limited to what no reused piece provides: the ticket contract and its checks, the graph builder for the runner port, the gate, the verdict handling and the run record. Any stage rule that an installed skill already holds is referenced, not copied.

### D4. State is files, with a check per stage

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

### D5. Ticket contract carries the safety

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
runner:
  default: subagents            # the only adapter in this change; `auto` and optional runners come in add-factory-hardening
  forbid_env: [ANTHROPIC_API_KEY]
escalation:                      # one tier up after a failed gate
  haiku: sonnet
  sonnet: opus
gates:
  commands: [ "make check" ]
limits:                          # every cap is configuration; a stage may override it
  max_parallel_workers: 2           # Pro plan default until a real ticket shows its token use
  max_retries_per_ticket: 2
  max_turns_per_worker: 40
  max_minutes_per_ticket: 30
  max_minutes_per_run: 240
  max_budget_usd: null            # optional client-side estimate; unset by default
  on_limit: pause                 # pause | stop
```

The numbers above are examples; the shipped defaults are set by the milestone 0 measurements. No limit, model id, command or threshold is a literal in code: the code reads a typed configuration object and enforces it. Configuration lives in `defaults.yaml` (shipped) and `factory.yaml` (project); logic lives in Python. On a subscription the binding constraint is the rate-limit window, so time, turns, workers and retries are the primary caps and the dollar figure is only an optional estimate.

A run that reaches a limit enters a `paused` state, not a failed one: it records which limit, the progress so far and what resuming would cost, and waits for a person to raise the limit, resume or stop.

**Model policy.** Opus does the thinking (plan, confidence, review, value skeptic), Sonnet structures (tickets, tests, retro) and builds harder tickets, Haiku builds simple tickets. A failed gate moves the ticket one tier up through `escalation`; the top tier escalates to a person.

The file holds aliases (`opus`, `sonnet`, `haiku`), and the agent adapter resolves an alias to the provider's model id.

### D7. Prompts are data

Each stage prompt is a YAML file with placeholders for the ticket, the spec slice and the contract. It names the installed skill to follow (for example the TDD skill for build) and holds only what is specific to the factory. Source text from specs, tickets and repositories is untrusted input. Prompts say so, and application checks, not prompt text, enforce limits.

### D8. "Done" is enforced in code

A `TaskCompleted` and a `SubagentStop` hook call `factory gate`, which re-runs the project's commands itself in a fresh process and checks the owned files. It never trusts the agent's report. A failing gate returns the block decision with the reason. The exact blocking contract of `SubagentStop` differs between doc pages, so it is tested in M0 and the JSON `decision: block` form is used.

### D9. Runner port with one adapter: the subagent baseline

The runner port has one adapter in this change: Claude Code subagents in one session. It needs only the `claude` CLI, uses the owner's subscription login and lets plugin hooks apply. The factory supplies the task graph, the decision gates and the worktree handling itself. Proven in milestone 0 (`docs/environment.md`, M0.20):

- Independent tickets use `isolation: worktree` in the agent file: each worker gets its own worktree and branch.
- A dependent ticket gets a worktree created with `git worktree add` from its dependency's branch, and an agent without isolation works in that directory.
- A worker is stopped with the stop tool, and its end is confirmed by polling liveness.
- A decision gate is a record in the run state; no dependent worker starts until a person resolves it.

**Implementation note (found while applying):** the `factory` engine is a Python program and cannot call the in-session Agent tool, so the baseline adapter starts each worker as a headless `claude -p` session in its own worktree (the same way the milestone 0 feature run did): one process per ticket, stopped by signalling its process group, liveness read from the process, tokens and turns read from `--output-format json`. It needs only the `claude` CLI and the subscription login, and plugin hooks apply. The configuration name stays `runner.default: subagents`.

A shared contract test suite (dependencies, one worktree per ticket, limits, gates, stop, retry, release) is written here against the baseline so later adapters can be held to the same behaviour. Optional runners (Orca, `claude --bg`), automatic runner choice, a live status and the remaining guards are the next change, `add-factory-hardening`. Agent Teams is experimental, shares one checkout, inherits the lead's bypass mode and cannot resume, so it is out of scope.

### D10. Loop guards are a table of configured rules

A retry cap alone does not stop a loop where each retry fails the same way, or where a run keeps escalating. Guards are a table of small named rules, each reading configuration, so the table grows without changing the engine:

| Guard | Detects | Action |
|---|---|---|
| Repeat failure | the same gate command fails with the same output hash `repeat_failure_threshold` times | escalate, do not retry |
| Circuit breaker | `circuit_breaker_escalations` consecutive escalated tickets | stop the run and require a person |

Every guard ends in an escalated, paused or stopped state with a record. None retries silently, and a paused run waits for a person with no timer that resumes it. Review ping-pong, stage re-entry, spike loop, gate-block cap and stall guards join the table in `add-factory-hardening`.

```yaml
guards:                           # each one is configuration
  repeat_failure_threshold: 2     # same failing command and same output hash
  circuit_breaker_escalations: 3  # consecutive escalated tickets stop the whole run
```

The numbers are examples; measurements from real runs set the shipped defaults.

### D11. Roles are profiles that can grow

Each stage's worker is defined by a role profile in configuration: model, effort, skills and context. In version 1 the skills list holds the one installed skill that stage delegates to, and the context list holds the stage's ICM contract and references. A project can add skills and context files to any stage in `factory.yaml`, and the factory passes them to that worker only; an unknown skill name fails at load. This is the extension point for specialised agents later: a role gets its own skills and its own slice of context without any change to the pipeline.

```yaml
stages:
  build:
    model: haiku
    effort: low
    skills: [test-driven-development]      # defaults to the stage's delegated skill
    context: [_shared/, references/build/] # defaults to the stage's ICM contract
```

## Risks / Trade-offs

- **Rate limits:** a swarm can use up a subscription window. Mitigation: a hard `max_parallel_workers`, retry caps and a token estimate printed before a run.
- **We build the graph, gates and worktree handling ourselves:** the baseline has none natively. Mitigation: they are small, proven in M0.20, and covered by the contract suite that later adapters reuse.
- **API billing:** the subscription guard refuses to start a run with an API key present; M0.2 confirms subscription use once.
- **Guard false positives:** a guard may stop a ticket that was making slow progress. Mitigation: every stop escalates to a person with the evidence, and thresholds are configuration.
- **Output hash is noisy:** timestamps and paths can make two identical failures differ. Mitigation: normalize known noise before hashing and test it with recorded failures.
- **Haiku may be too weak for some tickets:** per-ticket model override and one-tier escalation (Haiku, Sonnet, Opus) after a failed gate, not a global change.
- **Worker permissions:** `auto` or `acceptEdits` with an allowlist, one worktree per ticket, the owned-files check, and no push or merge rights in worker prompts.

## Migration Plan

New repository, no migration. Adopt in one project first. Rollback is deleting `factory.yaml` and `.factory/`.

## Open Questions

- Whether tickets should also be mirrored to Jira or Linear by default, or only on request.
- Which stage skills and context each role profile ships with, and how a project's extra skills are validated.
