## Context

The factory needs numbers: Haiku pass rate, token use per tier, regressions after a prompt change. `claude plugin eval` (milestone 1) checks that the plugin behaves; this change measures the stages. Everything runs on the claude.ai subscription, and all three candidate libraries default to a paid API judge.

The first trial (8 cases, Haiku and Sonnet, Opus as judge) found: about 250,000 tokens per run, because every `claude -p` call carries about 24,000 tokens of fixed overhead; equal 75% pass rates; and one unrelated flip between runs. A suite this small and this costly is an anecdote. The factory already records the cheap, real score on every ticket, so that is the main evidence.

## Goals / Non-Goals

**Goals:** typed datasets, deterministic checks, judged metrics through the CLI, models as parameters, comparable reports.
**Non-Goals:** Ragas and retrieval metrics, a hosted dashboard, evals on every ticket, any API-billed call.

## Decisions

### E1: Three layers, cheapest first
1. **Run records** (`factory eval from-runs`): the data of real tickets. No model call.
2. **Deterministic evaluators** (pydantic-evals) on stored outputs and fixtures. No model call.
3. **Judged metrics** (DeepEval) for what has no cheap score, such as review quality. Opt-in with `--judged`, release use, capped, advisory.

The gate stays code; a judged score never decides a ticket and never blocks a merge.

### E9: Run-record metrics
`factory eval from-runs [--change C ...] [--since DATE]` reads, for each ticket in `.factory/<change>/`: the dispatch records (model, retry, origin, outcome), the ticket state (status, retries, escalation), the gate result and the worker log (tokens), and the decision records (merge approved, rejected, closed). Per model tier it reports:

| Metric | Meaning |
|---|---|
| tickets | count, shown next to every rate |
| first-pass rate | tickets whose first dispatch passed the gate |
| retries per ticket | extra dispatches |
| escalation rate | tickets that moved up a tier or to a person |
| approval rate | tickets a person approved to merge |
| tokens per ticket | input, cache-creation and output tokens; null when unknown |

It refuses to print a verdict for a tier with fewer than `min_tickets` (default 20) and shows the counts instead. Two sets (for example two factory versions, selected by `--label`) compare per ticket id, listing flips first.

### E10: Noise is part of the report
A deterministic or judged run takes `--trials N`. The report shows each case's results across trials and marks a case flaky when its trials disagree. A flaky case never counts as a flip.

### E2: One judge port, one adapter (judged layer only)
`JudgePort.complete(prompt, schema) -> JudgeReply`. The adapter runs `claude -p --model <m> --output-format json < /dev/null` and parses from the first `{`. Both libraries call the port: a `DeepEvalBaseLLM` subclass and a custom pydantic-evals `Evaluator` wrap it. Library defaults are never used (spec: construction fails without a judge).

### E3: Models are parameters
```yaml
evals:
  dataset_dir: evals/cases
  subject: { model: haiku, effort: low }
  stages:
    tickets: { model: sonnet, effort: medium }
  judge: { model: opus, effort: medium }
  max_judge_calls: 40
  max_tokens: 1500000
  token_budget_per_case: 60000
```
Resolution order: command line, then `stages.<stage>`, then `subject`. Model ids are validated against the CLI's reported list at start. Aliases and full ids both work.

### E4: Judge independence
A judged run is refused when judge and subject model match. The default judge is the highest tier; Opus subject output is checked by deterministic evaluators or a person.

### E5: Prompts in YAML
Judge rubrics (ticket quality, review recall) live in `.yaml` files behind a typed loader. No prompt is inline.

### E6: Seeded defects
Review cases plant a known bug. Recall is the share of seeded defects named in findings. A review that approves a seeded bug fails the case.

### E7: Ports and layout
Hexagonal: `DatasetPort`, `SubjectRunnerPort` (reuses the runner port from core), `JudgePort`, `ReportPort`. The pipeline code does not import the eval libraries; only the eval adapters do.

### E8: Bounded cost
A run stops at `max_judge_calls` or `max_tokens` and reports finished and skipped cases. Tokens come from `claude -p --output-format json`; null when unavailable. The defaults are `max_judge_calls: 12` and `max_tokens: 600000` for a judged run, and the command prints the expected number of calls before it starts.

## Risks / Trade-offs

- Run records measure the work the factory was given, so the numbers are only as broad as the tickets. A tier can look good on easy tickets. Show counts and ticket size next to every rate.
- Judge shares blind spots with the builder, so seeded defects and deterministic checks carry the weight, and a judged score stays advisory.
- Judged runs spend Pro quota; opt-in, the cap and the call estimate limit it.
- Run records start small. Until `min_tickets` is reached the report says "not enough data" and does not rank tiers.
- DeepEval and pydantic-evals APIs move; versions are pinned and signatures checked against the installed release in task 1.1.
- Small datasets give noisy pass rates; the report shows counts, not only percentages.

## Open Questions

- Which 5 to 10 judged cases ship in the repository? Proposed: the 8 from the first trial, kept as a smoke set, not as a benchmark.
- Does the release gate in `add-factory-plugin` use only the deterministic suite? Proposed: yes.
