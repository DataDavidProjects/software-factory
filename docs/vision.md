# Software Factory: vision

The north star. One page; everything else links from here. Status: design only, nothing built.

| Doc | What |
|---|---|
| `docs/roadmap.md` | milestones 0 to 5 and the M0 tasks |
| `docs/reuse-map.md` | what we reuse, copy or reimplement |
| `openspec/changes/add-factory-*` | one change per milestone, each with proposal, design, specs, tasks |

## Principles

0. **The factory is a Claude Code plugin with its own release line.** Projects install it from a public marketplace, pin a version and upgrade deliberately, so the factory improves through its own CI/CD without touching project source.

1. **Model a real dev team.** Lead, planner, QA, developers, CI, reviewer, retro. Use it only for work a team would run through a normal flow. Simple tasks bypass it.
2. **Small verified increments.** Plan the next increment only. Each ends with a working, evidenced result a person sees before the next plan.
3. **Evidence, not claims.** The factory runs the checks and stores the output. An agent's "it works" counts for nothing.
4. **Works is not valuable.** A separate value stage tests whether the result changes anything against a baseline. Unmeasured value claims are listed as unproven.
5. **Own it, compose where it helps.** Orca runs workers, OpenSpec holds specs, installed skills hold stage know-how, ICM keeps each worker's context small. Third-party factories are never run as dependencies: useful parts are copied after a license check (with a `NOTICE`) or reimplemented.
6. **Claude only in v1,** on the subscription through Orca. The agent port stays for later.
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
| Workers, models, DAG, worktrees, gates | Orca |
| Specs | OpenSpec |
| Interview, TDD, review, QA, verification | installed skills: superpowers, mattpocock, gstack, `openspec-*` |
| Small context per worker | `icm-architect` |
| Whole-pipeline reference | `open-factory` (ludmal) and `zazencodes software-factory`: neither run yet, licenses unread. Copy parts if the license allows, else reimplement |
| Patterns | SWE-AF (role map, FIX/APPROVE/BLOCK, issue advisor), Bernstein, Microsoft Conductor |

## Design notes behind the factory

These come from the owner's private notes, all unreviewed assumptions; the repository does not depend on them.

| Topic | Notes |
|---|---|
| Pattern choice, agents | `LLM Application Pattern Choice`, `Agent Design Decisions` |
| Factory itself | `Cloud Software Factory`, `Factory Self-Improvement Loop`, `Agent Harness and Durable State` |
| Reviewer and evals | `Agent Eval Graders`, `Judge Evaluation with Refusal and Citation Tests`, `Eval Reliability pass@k and pass-all-k`, `Capability vs Regression Evals` |
| Cost and safety | `AI Cost and Latency Controls`, `AI Guardrails and Fallbacks`, `AI Observability and LLMOps` |
| Context | `Context Rot`, `Skill Progressive Disclosure`, `Folders Instead of Agents` |
| Learning from failure | `Agents That Learn from Mistakes` |

## Open risks

- Orca workers may bill an API key, not the subscription. Unverified: milestone 0.
- A swarm can exhaust a subscription window. Mitigation: parallel and retry caps.
- Neither reference factory has been run; both are third-party, unreviewed and of unknown license. Copy only after reading the license.
- Haiku may be too weak for some tickets. Mitigation: per-ticket model override and escalation.
- The triage rules and the regression-set size are first guesses.
- The mutation spot check and scenario runs add cost per ticket.

## Milestones

| M | Name | Change |
|---|---|---|
| 0 | Prove it: subscription check, reuse spike, first increment by hand | `docs/roadmap.md` |
| 1 | Plugin shell first (installable, versioned, upgradable, evaluated), then the walking skeleton | `add-factory-core` |
| 2 | Evidence and review | `add-factory-evidence-review` |
| 3 | Discovery: wish, interview, triage, confidence, increments | `add-factory-discovery` |
| 4 | Value check | `add-factory-value` |
| 5 | Feedback loop | `add-factory-feedback` |

Each milestone ends with a trial the owner sees before the next one starts. Code is written only for steps that hurt when done by hand.

## Decisions still needed

- Which small real feature, in which project, is the first increment (milestone 0).
- Create the public GitHub repository: name, owner and license (nothing is created or pushed without your approval).
- Whether `uv` is an acceptable prerequisite.
