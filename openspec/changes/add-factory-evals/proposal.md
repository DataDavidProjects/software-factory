## Why

Milestone 2b of the software factory (`docs/vision.md`). Without measurement the factory cannot tell whether Haiku passes real tickets, whether a prompt or role-profile change made a stage worse, or whether a new model tier is safe. Evals turn those questions into numbers, on the subscription, before the later stages are built on guesses.

## What Changes

- Add a `factory eval` command that runs a versioned dataset of seeded cases through a stage and writes a typed report.
- Add deterministic evaluators (pydantic-evals) over the gate result, diff scope, ticket schema, token budget and finding schema.
- Add judged metrics (DeepEval) for ticket quality and review recall, scored by a judge model run through the `claude` CLI on the subscription.
- Add a judge port with one adapter that runs `claude -p`; refuse to run when `ANTHROPIC_API_KEY` is set.
- Make every model a parameter: the model, effort and judge per case, per stage and per run are set in `factory.yaml` or on the command line, never in code.
- Compare runs: pass rate and token use per model tier, so the tier policy and escalation rules are set from data.
- Defer Ragas until a stage retrieves context.

## Capabilities

### New Capabilities

- `factory-evals`: datasets, deterministic and judged evaluators, the subscription judge, parametrized models, reports and run comparison.

### Modified Capabilities

- `factory-project-install`: `factory.yaml` gains a validated `evals` block, and `factory doctor` reports the eval dependencies.

## Impact

- Adds Python dependencies `pydantic-evals` and `deepeval`, pinned, installed only for the eval command and the release gate. Ragas is not added.
- Depends on `add-factory-core` (milestone 2) for the stages, gate and run record under test. The release pipeline of `add-factory-plugin` uses the deterministic suite as its behavior-eval gate.
- Judged evals spend subscription quota, so they run on demand and on release, never on every ticket.
