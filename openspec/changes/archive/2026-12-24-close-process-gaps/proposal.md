# Proposal

## Why

A review of the process found gaps. A permissions bug on the Fast route skips the access review, code changes after that review, and no step creates a branch, merges or archives.

## What Changes

- The access review depends on the diff, not on the route. It runs last, after the refactor.
- A slice starts on its own branch. After the user says done, it archives the OpenSpec change and merges locally.
- The user approves the brief on the Standard and Full routes only.
- A ticket names its route. A `hitl` ticket stops for the human step.
- The retro trigger counts one run of one ticket and restarts after a retro.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `factory-team`: gates and access review.
- `factory-planning`: ticket fields, start and close of a slice, trigger window.

## Impact

- The plan and slice skills, four role files, `retro.py`, `README.md`, `docs/`.
