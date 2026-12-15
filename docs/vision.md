# Software Factory: vision

The north star. One page; everything else links from here. Status: design only, nothing built.

## The experience

You own one factory and improve it over time. You install it into any repository as a Claude Code plugin, pin a version, and run it on work a real team would run through a normal flow. You state a wish, answer a few questions, approve a plan, and watch small verified increments arrive. The factory records what happened and proposes improvements to itself. You decide each one, and a release carries it to every project that chooses to upgrade.

## Map of the docs and specs

| Doc | What |
|---|---|
| `docs/roadmap.md` | milestones and the milestone 0 tasks |
| `docs/reuse-map.md` | what we reuse, copy or reimplement |
| `docs/glossary.md` | the terms used across the specs |
| `openspec/changes/` | one change per milestone, archived in order |

| M | Change | Capabilities (specs) | Proves |
|---|---|---|---|
| 0 | none (`docs/roadmap.md`) | none | subscription use, runner choice, plugin facts, a hand-run increment |
| 1a | `add-factory-plugin` | `factory-distribution` | install, pin, upgrade, rollback, release pipeline, public-repo hygiene |
| 1b | `add-factory-core` | `factory-pipeline`, `factory-ticket-contract`, `factory-orca-runner`, `factory-gate`, `factory-project-install`, `factory-run-record` | plan, tickets, build, gate end to end |
| 1c | `add-factory-guardrails` | `factory-observability`, `factory-loop-guard` | a run is watchable from files and no loop runs silently |
| 2 | `add-factory-evidence-review` | `factory-evidence`, `factory-review` | "done" means evidenced; independent review |
| 3 | `add-factory-discovery` | `factory-discovery`, `factory-triage`, `factory-increments` | wish, interview, triage, confidence, rolling increments |
| 4 | `add-factory-value` | `factory-value-check` | "works" is separated from "worth keeping" |
| 5 | `add-factory-feedback` | `factory-feedback-loop` | the factory proposes its own improvements |

Each milestone ends with a trial you see before the next one starts. Code is written only for steps that hurt when done by hand.

## Architecture in one picture

```
public repo = marketplace + plugin            each project
  skills   one thin skill per stage    ->      .claude/settings.json   marketplace entry
  agents   role + model in frontmatter         factory.yaml            version pin, config
  hooks    block "done" without evidence       .factory/<change>/      run state as files
  bin/factory  deterministic commands
  prompts, templates, migrations        runner port: subagents | claude --bg | Orca
```

Skills steer, scripts enforce, hooks block. An agent never decides alone that a ticket passed. Every cap and guard is configuration; a run that hits one pauses or escalates, never loops silently, and `factory status` shows it live from the run record.

## Principles


0. **The factory is a Claude Code plugin with its own release line.** Projects install it from a public marketplace, pin a version and upgrade deliberately, so the factory improves through its own CI/CD without touching project source.

1. **Model a real dev team.** Lead, planner, QA, developers, CI, reviewer, retro. Use it only for work a team would run through a normal flow. Simple tasks bypass it.
2. **Small verified increments.** Plan the next increment only. Each ends with a working, evidenced result a person sees before the next plan.
3. **Evidence, not claims.** The factory runs the checks and stores the output. An agent's "it works" counts for nothing.
4. **Works is not valuable.** A separate value stage tests whether the result changes anything against a baseline. Unmeasured value claims are listed as unproven.
5. **Own it, compose where it helps.** Orca runs workers, OpenSpec holds specs, installed skills hold stage know-how, ICM keeps each worker's context small. Third-party factories are never run as dependencies: useful parts are copied after a license check (with a `NOTICE`) or reimplemented.
6. **Claude only in v1,** on the subscription. The agent port and the runner port stay open for later.
7. **A person decides** at the plan gate, the merge gate and every change to the factory itself.

## The flow

```
wish (one sentence)
  -> interview: one question at a time, each with a recommended answer, max 7
  -> brief: outcome, actor, success criteria, VALUE HYPOTHESIS (signal, baseline,
     drop condition), constraints, non-goals, risks                           [you confirm]
  -> triage: use-factory | do-directly | needs-clarification                  [you may override]
  -> 01 plan: design thinking + one OpenSpec change for the NEXT increment    (Opus)
  -> 02 confidence: assumptions + evidence -> go | spike-first | ask-more
        spike-first: time-boxed spike, code discarded, answer kept
  -> plan gate                                                                [you approve]
  -> 03 tickets: small .md files, <=5 criteria, owned files, dependencies     (Sonnet)
  -> 04 tests: BDD + UX acceptance tests, plus hidden scenarios               (Sonnet)
  -> 05 build: TDD, one worker and one worktree per ticket, retry cap 2       (Haiku/Sonnet)
  -> 06 gate: factory runs checks, app, scenarios; fail-before/pass-after     (code, no model)
  -> 07 review: fresh session; approve | reject | escalate                    (Opus)
  -> merge gate                                                               [you approve]
  -> increment demo: all scenarios on the running result                      [you see it]
  -> 08 value: claims ledger, reachability, skeptic pass; keep|rework|drop    [you decide]
       signal rechecked after merge; shipped-without-value rate reported
  -> retro: feedback loop proposes factory changes                            [you decide each]
  -> next increment
```

State is files: `.factory/<change-id>/NN_stage/` with a `CONTEXT.md` contract and a `check.md` (`pass` or `fail: why`) per stage.

## Team map

| Real team | Factory | Model |
|---|---|---|
| Product owner, lead | wish, interview, plan, confidence | Opus |
| Refinement, planning | tickets | Sonnet |
| QA | tests | Sonnet |
| Developers | build swarm | Haiku or Sonnet |
| CI | gate | no model |
| Code review | review | Opus |
| Retro | feedback loop | Sonnet |
| Product sense | value check (skeptic pass) | Opus |

## Feedback system

Signals: your decisions at the gates (strongest), the value outcome after merge (the main metric: share of increments shipped without value), the run record. An implementation-blind critic finds failure modes, a script counts them, a proposal is written above a threshold, you decide, an approved change becomes one release candidate, and a regression set of past tickets gates it on flips (any pass-to-fail blocks). The factory never edits its own gates, tests, lint, hold categories or config.

## What exists and what we reuse

| Need | Use |
|---|---|
| Workers, models, DAG, worktrees, gates | the runner port: subagents (default), `claude --bg`, Orca; M0 picks |
| Specs | OpenSpec |
| Interview, TDD, review, QA, verification | installed skills: superpowers, mattpocock, gstack, `openspec-*` |
| Small context per worker | `icm-architect` |
| Release practice | reimplemented from `superpowers` (MIT): one version file, bump script, drift audit, structure tests, separate evals |
| Whole-pipeline references | `open-factory` (MIT reported; ideas: holdout scenarios, fix-round cap, circuit breaker) and `zazencodes` (GPL-3.0 reported; ideas only). Neither enforces gates in code; we do |
| Concepts only | Claude Managed Agents (API-billed, so not a runtime): agent / environment / session split, versioned agent config, rubric plus separate grader with a hard iteration cap, per-run budget cap that pauses, typed events |
| Patterns | SWE-AF (role map, FIX/APPROVE/BLOCK), Bernstein, Microsoft Conductor |

## Open risks

- Orca workers may bill an API key, not the subscription. Unverified: milestone 0.
- A swarm can exhaust a subscription window. Mitigation: parallel and retry caps.
- Neither reference factory has been run; both are third-party, unreviewed and of unknown license. Copy only after reading the license.
- Haiku may be too weak for some tickets. Mitigation: per-ticket model override and escalation.
- The triage rules and the regression-set size are first guesses.
- The mutation spot check and scenario runs add cost per ticket.

## Decisions still needed

- Which small real feature, in which project, is the first increment (milestone 0).
- Whether to add a run budget with a pause state and typed event names to the run record (concepts from Managed Agents).
- Which runner becomes the default after the milestone 0 comparison.

