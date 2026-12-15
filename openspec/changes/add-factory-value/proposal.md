## Why

Milestone 4. A passing gate answers "does it work", not "is it worth keeping". AI reports value it never measured, so a separate stage tests value against a baseline and a person decides.

## What Changes

- Extend the brief with a value hypothesis: who benefits, the observable signal, the baseline and the drop condition; measure the baseline in the plan stage.
- Add a claims ledger tagging value claims as evidenced, observed or asserted; asserted claims print as unproven.
- Add reachability and no-op checks and a skeptic pass in a fresh session.
- Add a human value gate (keep, rework, drop) with drop as the default when nothing is evidenced.
- Recheck the signal after merge and report the share of increments shipped without value.

## Capabilities

### New Capabilities

- `factory-value-check`: hypothesis, baseline, ledger, checks, skeptic, human gate, outcome and rate.

### Modified Capabilities

- `factory-pipeline`: the value stage joins the default pipeline.

## Impact

- Requires `add-factory-discovery` (the brief) to be archived first.
- Some value cannot be measured before building; those results cap at `unproven`.
