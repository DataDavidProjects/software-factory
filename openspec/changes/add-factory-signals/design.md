## Context

The plugin has three hooks today, and they only gate tickets. Scope is factory runs only: the worktree name `<change>-T-nnn` already identifies a ticket (`identify` in `hook_gate.py`). Claude Code offers 35 hook events. A hook receives `session_id`, `transcript_path`, `cwd` and event fields on stdin. No hook can ask the user a question, and `command` hooks cost no tokens. The transcript is a JSONL file whose format is not a documented contract. Milestone 2b already reads run records with `FileRunHistory` and loads cases with a typed loader.

## Goals / Non-Goals

**Goals:** record real sessions without any interruption, turn real failures into reviewable eval cases, keep everything local and redacted.
**Non-Goals:** rating questions, model-based signal detection, any network call, automatic edits to prompts or gates (milestone 7 decides those), cloud storage.

## Decisions

### G1: Two hooks, command type only
Each hook first calls `identify` on the working directory. If it finds no ticket worktree, it exits at once and writes nothing. `PostToolUse` appends the tool name, the exit status and the duration, with no output text. `SessionEnd` builds the digest from the transcript and the event log, then deletes the event log. Each hook exits with code 0 on any error. A hook must finish in well under a second on the normal path.

### G2: Snapshot a digest at session end
The transcript may be pruned or change format. So `SessionEnd` writes a small digest and the miner reads only digests and run records. A `factory signals backfill` command builds digests from old transcripts that still exist, with the same tolerant reader.

### G3: Redaction first, in one place
One `Redactor` port with a rule table: secret patterns, emails, home paths, environment values. Every writer calls it. If it raises an error, the writer stores nothing. Tests feed known secrets and assert they never reach the disk.

### G4: Signal rule table
Each signal type is one small function over a digest or a run record, listed in one table. Types: gate failed, retry, escalation, merge rejected, user edit before merge, permission denied, commit reverted. Adding a type means adding one row and one function.

### G5: No interaction heuristics
A factory worker has no live user, so interrupt and repeated-request signals do not apply. The user's judgment enters through run records: merge approved or rejected, and edits to worker files before the merge.

### G6: Case proposal and approval
A proposed case is a YAML file in the `add-factory-evals` case format plus `source` (session, signal) and `status: proposed`. `approve` validates it with the existing loader, strips the status and moves it. `reject` records the id so the miner never proposes it again.

### G7: Storage
`.factory/feedback/{events,sessions,proposed,rejected}/`, git-ignored by the install step. Files are JSON or YAML with a `schema` number. `purge` removes the folder.

### G8: Where it fits
The case format and the loader come from `add-factory-evals`. Milestone 7 uses approved cases as the regression set. This change adds no prompt or gate edit.

## Risks / Trade-offs

- **Sensitive data.** Tool commands can hold private text. Mitigation: redaction before write, local only, `purge`, and a hook that records nothing when `factory.yaml` sets `signals.enabled: false`.
- **Transcript drift.** A format change breaks the reader. Mitigation: tolerant reader, skipped-line count, and a doctor check that warns when most lines are skipped.
- **Noise.** A signal can come from a bad ticket and not from a bad worker. Mitigation: only a person approves cases, and the report states the count.
- **Bias.** Failures draw the cases, so the set overstates the failure rate. The set is for regression, not for a pass rate.
- **Decision (owner).** Only factory runs are recorded. Ordinary sessions are out of scope. A later change may add them with its own privacy review.
