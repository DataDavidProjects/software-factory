## Why

`dimora` dropped the three-reviewer mutation flow. It now runs one access review, only for slices that touch permissions, and attacks as real callers. The factory follows.

## What Changes

- **BREAKING**: remove the mutation batch and the verdict tally.
- The reviewer becomes one access reviewer, run only when needed.
- The tester runs each action as the real caller.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `factory-team`: remove mutation and tally, add the access review.

## Impact

Fewer tools. `.factory/config.json` keeps `test_command`, `base_ref` and `knowledge`.
