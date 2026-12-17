# Stage: tickets

## Job
Cut the approved plan into small tickets.

## Inputs
### Reference
- `_shared/rules.md`
- `references/tickets/guide.md`
### Working
- `openspec/changes/<change>/`

## Do NOT load
Other tickets, other stages' outputs, previous runs.

## Process
1. Read the working inputs.
2. Do the one job above.
3. Write the outputs and the check.

## Outputs
- `<change>/03_tickets/check.md`

## Check
First line of `check.md` is `pass` or `fail: <reason>`.
