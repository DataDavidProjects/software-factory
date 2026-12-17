# Stage: build

## Job
Build one ticket in its own worktree.

## Inputs
### Reference
- `_shared/rules.md`
- `references/build/guide.md`
### Working
- `<change>/03_tickets/<ticket>.md`

## Do NOT load
Other tickets, other stages' outputs, previous runs.

## Process
1. Read the working inputs.
2. Do the one job above.
3. Write the outputs and the check.

## Outputs
- `<change>/05_build/<ticket>/result.md`

## Check
First line of `check.md` is `pass` or `fail: <reason>`.
