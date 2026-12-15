## Context

Milestone 1b of the software factory (see `docs/vision.md`). It builds on the plugin shell from `add-factory-plugin` (1a) and delivers the walking skeleton: a project can install the factory, state a plan, have it approved, cut small tickets, build each in its own worktree on a Claude model through Orca, and pass a deterministic gate. Later milestones add tests and review, discovery, value and feedback.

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
cli/           `bin/factory` commands: init, doctor, check, gate, run, status, retry, approve (the plugin shell is `add-factory-plugin`)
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
limits:                          # every cap is configuration; a stage may override it
  max_parallel_workers: 3
  max_retries_per_ticket: 2
  max_turns_per_worker: 40
  max_minutes_per_ticket: 30
  max_minutes_per_run: 240
  max_budget_usd: null            # optional client-side estimate; unset by default
  on_limit: pause                 # pause | stop
guards:                           # loop guards; each one is configuration
  max_review_rounds: 2
  max_stage_reentries: 2
  max_spikes_per_increment: 2
  max_gate_blocks_per_worker: 3   # below Claude Code's own cap of 8 stop-hook continuations
  repeat_failure_threshold: 2     # same failing command and same output hash
  stall_minutes: 10               # a worker with no new event
  circuit_breaker_escalations: 3  # consecutive escalated tickets stop the whole run
```

The numbers above are examples; the shipped defaults are set by the milestone 0 measurements. No limit, model id, command or threshold is a literal in code: the code reads a typed configuration object and enforces it. Configuration lives in `defaults.yaml` (shipped) and `factory.yaml` (project); logic lives in Python. On a subscription the binding constraint is the rate-limit window, so time, turns, workers and retries are the primary caps and the dollar figure is only an optional estimate.

A run that reaches a limit enters a `paused` state, not a failed one: it records which limit, the progress so far and what resuming would cost, and waits for a person to raise the limit, resume or stop.

The file holds aliases (`opus`, `sonnet`, `haiku`), and the agent adapter resolves an alias to the provider's model id.

### D7. Prompts are data

Each stage prompt is a YAML file with placeholders for the ticket, the spec slice and the contract. It names the installed skill to follow (for example the TDD skill for build) and holds only what is specific to the factory. Source text from specs, tickets and repositories is untrusted input. Prompts say so, and application checks, not prompt text, enforce limits.

### D8. "Done" is enforced in code

A `TaskCompleted` and a `SubagentStop` hook call `factory gate`, which re-runs the project's commands itself in a fresh process and checks the owned files. It never trusts the agent's report. A failing gate returns the block decision with the reason. The exact blocking contract of `SubagentStop` differs between doc pages, so it is tested in M0 and the JSON `decision: block` form is used.

### D16. Observability and loop guards

**Observability.** The run record is the single source: typed, append-only events (`stage.started`, `worker.started`, `gate.failed`, `review.rejected`, `limit.reached`, `run.paused`, `decision.recorded`). `factory status` reads it and shows, per ticket, the stage, the worker, elapsed time, the last event, retries and the current limit usage, so a person can watch a run without opening a transcript. Each dispatch stores turns, wall time, exit reason and, when the runner exposes them, tokens and cost; when it does not, those fields are null and never guessed. An optional exporter port (off by default) can send the same events to an OpenTelemetry backend later; the file stays the source of truth.

**Loop guards.** A retry cap alone does not stop a loop where each retry fails the same way, where a reviewer and a builder bounce a ticket, or where a stage re-enters itself. Guards are a table of small named rules, each reading configuration:

| Guard | Detects | Action |
|---|---|---|
| Repeat failure | the same gate command fails with the same output hash `repeat_failure_threshold` times | escalate, do not retry |
| Review ping-pong | more than `max_review_rounds` reject-and-rework cycles on one ticket | escalate to a person |
| Stage re-entry | a stage entered more than `max_stage_reentries` times in one run | pause |
| Spike loop | more than `max_spikes_per_increment` spike-first outcomes | pause and ask for a decision |
| Gate-block cap | the gate hook blocked one worker `max_gate_blocks_per_worker` times | stop the worker and escalate |
| Stall | no new event from a worker for `stall_minutes` | stop it and mark it lost, never passed |
| Circuit breaker | `circuit_breaker_escalations` consecutive escalated tickets | stop the run and require a person |

Every guard ends in an escalated, paused or stopped state with a record. None retries silently, and a paused run waits for a person with no timer that resumes it.

### D9. Runner port with three adapters

| Adapter | Use | Status |
|---|---|---|
| Subagents in one session | default; same subscription; hooks apply | build first |
| `claude --bg` background sessions | worktrees by default; poll with `claude agents --json` | M0 spike |
| Orca workers | visible, parallel, task graph, decision gates | M0 spike; the adapter in group 5 |

Agent Teams is experimental, shares one checkout, inherits the lead's bypass mode and cannot resume, so it is out of scope for version 1. M0 measures the three adapters on speed, rate-limit use and visibility, and the result picks the default.

## Risks / Trade-offs

- **Rate limits:** a swarm can use up a subscription window. Mitigation: a hard `max_parallel_workers`, retry caps and a token estimate printed before a run.
- **Orca is a moving dependency:** flags can change. Mitigation: one adapter and an adapter test against the installed CLI.
- **Billing unproven:** milestone 0 verifies it; the project stops if workers bill an API key.
- **Haiku may be too weak for some tickets:** per-ticket model override and escalation, not a global change.
- **Worker permissions:** `auto` or `acceptEdits` with an allowlist, one worktree per ticket, the owned-files check, and no push or merge rights in worker prompts.

## Migration Plan

New repository, no migration. Adopt in one project first. Rollback is deleting `factory.yaml` and `.factory/`.

## Open Questions

- Whether Orca exposes tokens or cost per worker. If not, only wall time and retry counts are recorded.
- Whether tickets should also be mirrored to Jira or Linear by default, or only on request.
- Which of the three runner adapters becomes the default after M0.
