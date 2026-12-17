# Stage: gate

## Job
Run the deterministic gate on one ticket. This stage is code, not a model.

## Inputs
### Reference
- `_shared/rules.md`

### Working
- `<change>/05_build/<ticket>/result.md`

## Do NOT load
Other tickets, other stages' outputs, previous runs.

## Process
1. Read the working inputs.
2. Do the one job above.
3. Write the outputs and the check.

## Outputs
- `<change>/06_gate/<ticket>/gate.json`

## Check
First line of `check.md` is `pass` or `fail: <reason>`.
