# Software Factory: vision

The north star, one page. Status: design only, nothing built.

## The experience

You own one factory and improve it over time. You install it into any repository as a Claude Code plugin, pin a version, and run it on work a real team would run through a normal flow. You state a wish, answer a few questions, approve a plan, and watch small verified increments arrive. The factory records what happened and proposes improvements to itself. You decide each one, and a release carries it to every project that chooses to upgrade.

## Principles

0. **The factory is a Claude Code plugin with its own release line.** Projects install it from a public marketplace, pin a version and upgrade deliberately, so the factory improves through its own CI/CD without touching project source.

1. **Model a real dev team.** Lead, planner, QA, developers, CI, reviewer, retro. Use it only for work a team would run through a normal flow. Simple tasks bypass it.
2. **Small verified increments.** Plan the next increment only. Each ends with a working, evidenced result a person sees before the next plan.
3. **Evidence, not claims.** The factory runs the checks and stores the output. An agent's "it works" counts for nothing.
4. **Works is not valuable.** A separate value stage tests whether the result changes anything against a baseline. Unmeasured value claims are listed as unproven.
5. **Own it, compose where it helps.** A runner port runs workers (headless `claude -p` workers first; Orca and `claude --bg` as optional adapters in milestone 3), OpenSpec holds specs, installed skills hold stage know-how, ICM keeps each worker's context small. Third-party factories are never run as dependencies: useful parts are copied after a license check (with a `NOTICE`) or reimplemented.
6. **Claude only in v1, on the subscription, never the API.** Every runner launches `claude` under the claude.ai login, so none adds a billing path; a guard refuses to start a run when an API key is present or, with Orca, when its selected account is not the claude.ai login. Orca is never required. The agent port and the runner port stay open for later.
7. **A person decides** at the plan gate, the merge gate and every change to the factory itself.

## Grows in small steps

Start thin and prove it on a real feature, then add one capability at a time. Roles are profiles of model, effort, skills and context, so a specialised agent with its own skills and context can be added later without changing the pipeline.

## The idea in four layers

| Layer | Who | Model | Owner of the decision |
|---|---|---|---|
| Think | lead, planner, reviewer, value skeptic | Opus | a person approves the plan |
| Structure | tickets, tests, retro | Sonnet | checks in code |
| Execute | build swarm, one worktree per ticket | Haiku, escalating to Sonnet | the gate, never the agent |
| Verify | gate, hooks, guards | no model | a person approves the merge |

Everything runs on the Claude subscription, never an API key.

## Map of the docs and specs

| Doc | What |
|---|---|
| `docs/pipeline.md` | the flow, team map, model policy, feedback system |
| `docs/architecture.md` | plugin picture, runner port (headless workers, optional Orca later), state files, what we reuse |
| `docs/roadmap.md` | milestones 0 to 6 and their order |
| `docs/milestone-0.md` | the blocking and research tasks of milestone 0 |
| `docs/risks.md` | open risks and decisions still needed |
| `docs/reuse-map.md` | what we reuse, copy or reimplement |
| `docs/glossary.md` | the terms used across the specs |
| `openspec/changes/` | one change per milestone, archived in order |

| M | Change | Capabilities (specs) |
|---|---|---|
| 0 | none | none |
| 1 | `add-factory-plugin` | `factory-distribution` |
| 2 | `add-factory-core` | `factory-pipeline`, `factory-ticket-contract`, `factory-runner`, `factory-gate`, `factory-project-install`, `factory-run-record`, `factory-loop-guard` |
| 3 | `add-factory-hardening` | `factory-observability`; extends `factory-runner`, `factory-loop-guard`, `factory-project-install` |
| 4 | `add-factory-evidence-review` | `factory-evidence`, `factory-review` |
| 5 | `add-factory-discovery` | `factory-discovery`, `factory-triage`, `factory-increments` |
| 6 | `add-factory-value` | `factory-value-check` |
| 7 | `add-factory-feedback` | `factory-feedback-loop` |
