## Why

Milestone 4. AI often claims things work when they do not. The skeleton's gate only runs commands; this change makes "done" mean evidenced, adds the tests stage so acceptance tests exist before code, and adds an independent model review.

## What Changes

- Add the tests stage: BDD and UX acceptance tests per ticket, written without access to the implementation, covering every acceptance criterion.
- Add evidence rules: factory-run checks only, scenarios run against the running app, fresh verifier sessions, fail-before and pass-after tests, a mutation spot check, flaky detection, and done requires stored evidence.
- Add the review stage with exactly three outcomes (approve, reject, escalate), a reviewer that cannot override the gate, hidden scenarios, and a gate failure when a diff weakens checks.
- Record verdicts.

## Capabilities

### New Capabilities

- `factory-evidence`: what counts as evidence and how it is captured.
- `factory-review`: reviewer outcomes, independence, hidden scenarios, no weakening of checks.

### Modified Capabilities

- `factory-pipeline`: tests and review stages join the default pipeline.
- `factory-ticket-contract`: every acceptance criterion has a test.
- `factory-run-record`: verdicts are recorded.

## Impact

- Adds work per ticket (scenario runs, mutation sample, fresh sessions); the sample size is tuned in the trial.
- Requires `add-factory-core` to be archived first.
