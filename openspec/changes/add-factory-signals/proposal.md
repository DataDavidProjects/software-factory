## Why

The eval cases today are invented, and a judged eval costs too many tokens on a Pro plan. Real factory runs hold real inputs and real failures. The factory must learn from them without a rating question that interrupts the user.

## What Changes

- Add hooks that run as local commands. They call no model and never ask the user anything.
- The hooks act only inside a factory run, that is, in a ticket worktree of a factory change. They record a digest of each worker session: the tool outcomes, the gate results and the final diff. The ticket file and the run records already hold the prompt and the decisions. A redaction step removes secrets and personal paths before anything is written.
- Add a miner, `factory signals mine`. It reads the digests and the run records and proposes eval cases with `status: proposed`. It makes no model call.
- Add `factory signals review` and `factory signals approve`. A person approves a case with one command. Only approved cases move to `evals/cases/`.
- Add a counts report. Every rate shows its count, and the report refuses to rank below a minimum count.
- Keep all data local, under `.factory/feedback/`, and git-ignored.

## Capabilities

### New Capabilities

- `factory-signals`: the hooks, the session digest, the redaction, the storage and the privacy limits.
- `factory-eval-mining`: signal detection, case proposal, human approval and the counts report.

### Modified Capabilities

None.

## Impact

- Adds two plugin hooks: `PostToolUse` and `SessionEnd`. Both do nothing outside a factory ticket worktree. The existing hooks stay as they are.
- Sessions outside a factory run are never recorded.
- Feeds `add-factory-evals` (the case format) and `add-factory-feedback` (milestone 7 reads the approved cases as its regression set).
- The transcript format is not a documented contract. The reader must tolerate unknown lines.
