## Why

Milestone 7. The factory should improve from its own runs and from the owner's decisions, without ever editing its own safeguards. Repeated failures become proposals, a person decides, and changes ship as versioned, regression-gated releases.

## What Changes

- Record human gate decisions, the value outcome and the run record as feedback signals.
- Run a retrospective with an implementation-blind critic that reads records only, count failures by stage and symptom, and write proposals above a threshold into a ledger that never repeats rejected items.
- Apply an accepted change as one release candidate on a single version line, promoted only if the regression set shows no pass-to-fail case.
- Forbid automatic changes to gates, tests, lint, hold categories, permissions and configuration.
- Store approved lessons in the reference file of the stage they concern; give each shipped skill an eval and report skills the model no longer needs.

## Capabilities

### New Capabilities

- `factory-feedback-loop`: signals, retrospective, proposals, versioned releases, regression gate, safeguards, lessons, skill evals.

### Modified Capabilities

None.

## Impact

- Requires milestones 1 to 6 to have produced records.
- Needs a regression set of past tickets with a hidden subset; its size is measured in the trial.
