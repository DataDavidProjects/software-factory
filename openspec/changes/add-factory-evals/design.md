## Context

The factory needs numbers: Haiku pass rate, token use per tier, regressions after a prompt change. `claude plugin eval` (milestone 1) checks that the plugin behaves; this change measures the stages. Everything runs on the claude.ai subscription, and all three candidate libraries default to a paid API judge.

## Goals / Non-Goals

**Goals:** typed datasets, deterministic checks, judged metrics through the CLI, models as parameters, comparable reports.
**Non-Goals:** Ragas and retrieval metrics, a hosted dashboard, evals on every ticket, any API-billed call.

## Decisions

### E1: Two layers
Deterministic evaluators (pydantic-evals) run every time and cost nothing. Judged metrics (DeepEval) run on demand and on release. The gate stays code; judged scores never decide a ticket.

### E2: One judge port, one adapter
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
  max_tokens: 400000
  token_budget_per_case: 30000
```
Resolution order: command line, then `stages.<stage>`, then `subject`. Model ids are validated against the CLI's reported list at start. Aliases and full ids both work.

### E4: Judge independence
The run is refused when judge and subject model match. The default judge is the highest tier; Opus subject output is checked by deterministic evaluators or a person.

### E5: Prompts in YAML
Judge rubrics (ticket quality, review recall) live in `.yaml` files behind a typed loader. No prompt is inline.

### E6: Seeded defects
Review cases plant a known bug. Recall is the share of seeded defects named in findings. A review that approves a seeded bug fails the case.

### E7: Ports and layout
Hexagonal: `DatasetPort`, `SubjectRunnerPort` (reuses the runner port from core), `JudgePort`, `ReportPort`. The pipeline code does not import the eval libraries; only the eval adapters do.

### E8: Bounded cost
A judged run stops at `max_judge_calls` or `max_tokens` and reports finished and skipped cases. Tokens come from `claude -p --output-format json`; null when unavailable.

## Risks / Trade-offs

- Judge shares blind spots with the builder, so seeded defects and deterministic checks carry the weight.
- Judged runs spend Pro quota; the cap and on-demand rule limit it.
- DeepEval and pydantic-evals APIs move; versions are pinned and signatures checked against the installed release in task 1.1.
- Small datasets give noisy pass rates; the report shows counts, not only percentages.

## Open Questions

- Which 5 to 10 cases first? Proposed: two small tickets, one vague ticket, one seeded bug, one oversized ticket.
- Does the release gate in `add-factory-plugin` use only the deterministic suite? Proposed: yes.
