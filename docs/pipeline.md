# Pipeline

How one change moves from a wish to a kept result, who does each step and which model runs it.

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

## Model policy

| Tier | Model | Used for |
|---|---|---|
| Think | Opus | wish, plan, confidence, review, value skeptic |
| Structure | Sonnet | tickets, tests, retro; harder builds |
| Execute | Haiku | simple builds |
| None | code | gate |

A failed gate moves a ticket one tier up (Haiku, Sonnet, Opus), then escalates to a person. All of it runs on the subscription; the binding cap is the rate-limit window, so workers, retries, turns and minutes are configured limits.

## Feedback system

Signals: your decisions at the gates (strongest), the value outcome after merge (the main metric: share of increments shipped without value), the run record. An implementation-blind critic finds failure modes, a script counts them, a proposal is written above a threshold, you decide, an approved change becomes one release candidate, and a regression set of past tickets gates it on flips (any pass-to-fail blocks). The factory never edits its own gates, tests, lint, hold categories or config.
