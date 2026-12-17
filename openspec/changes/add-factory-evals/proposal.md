## Why

Milestone 2b of the software factory (`docs/vision.md`). The factory needs numbers on whether Haiku passes real tickets, whether a prompt or role change made a stage worse, and whether a model tier is safe. The first trial showed what does not work on a Pro subscription: a judged suite of 8 invented cases cost about 250,000 tokens per run, could not separate Haiku from Sonnet, and moved on one unrelated case between runs. Evaluating an agent is like evaluating a developer: it needs many real tasks over time, not a few staged ones.

The second brain agrees. A domain suits evals when there is a cheap score, mistakes are catchable and the work repeats daily; coding has all three because a test passes or fails. The factory already produces that score on every ticket. So the evidence is the gate and the run records, and a model judge is a small, opt-in extra.

## What Changes

- Add `factory eval from-runs`: pass rate on the first dispatch, retries, escalations, merge approvals and rejections, and tokens per ticket and per model tier, read from the run records the engine already writes. It costs no model call.
- Keep the deterministic evaluators (pydantic-evals) over the gate result, diff scope, ticket schema, finding schema and token budget. They call no model.
- Keep the report and compare commands, and add flips (pass to fail, fail to pass) per ticket, the repeat-trial count and a minimum-sample warning so one noisy flip is not read as a result.
- Make judged metrics (DeepEval) opt-in: off by default, enabled by `--judged`, intended for release checks on review quality, capped by a small call limit, and never a gate.
- Keep the judge port, the `claude -p` adapter and the subscription guard. Refuse to run when `ANTHROPIC_API_KEY` is set.
- Make every model a parameter: the model, effort and judge per stage and per run come from `factory.yaml` or the command line, never from code.
- Defer Ragas until a stage retrieves context.

## Capabilities

### New Capabilities

- `factory-evals`: run-record metrics, deterministic evaluators, opt-in judged metrics, the subscription judge, parametrized models, reports and run comparison.

### Modified Capabilities

- `factory-project-install`: `factory.yaml` gains a validated `evals` block, and `factory doctor` reports the eval dependencies.

## Impact

- Adds Python dependencies `pydantic-evals` and `deepeval`, pinned, installed only for the eval command. Run-record metrics need neither.
- Depends on `add-factory-core` (archived) for the run record, the gate and the dispatch records.
- Judged runs spend subscription quota, so they are off by default and capped. The default evidence costs nothing beyond the builds the factory already runs.
