## 1. Foundations

- [ ] 1.1 Read the current hooks reference and record the exact input fields of `PostToolUse` and `SessionEnd`, and the transcript line types seen in a real session, in `docs/environment.md`; verify with one real session capture.
- [ ] 1.2 Add the `signals` block to `factory.yaml` (`enabled`, `max_cases_per_run`, `min_tickets`) with validation; verify an unknown key and a negative `min_tickets` fail.
- [ ] 1.3 Reuse the subscription guard for `factory signals`; verify an API key stops every command before any file write.

## 2. Redaction and storage

- [ ] 2.1 Implement the `Redactor` port and the rule table for secrets, emails, home paths and environment values; verify known secrets never reach a written file.
- [ ] 2.2 Implement the storage layout, the schema numbers, the git-ignore step and `factory signals purge`; verify purge empties the folder and prints the count.
- [ ] 2.3 Verify a failing redactor stores nothing and a failing write exits with code 0.

## 3. Hooks and digest

- [ ] 3.1 Add the `PostToolUse` hook to `hooks.json` and the `factory signals record` command; verify no output on stdout, exit code 0 on every error, and no file written outside a ticket worktree.
- [ ] 3.2 Implement the tolerant transcript reader; verify an unknown line type is skipped and counted.
- [ ] 3.3 Implement the `SessionEnd` hook and the digest builder; verify a digest holds no file text and no tool output.
- [ ] 3.4 Implement `factory signals backfill`; verify old transcripts produce the same digest as the live hook.
- [ ] 3.5 Measure hook time on a large session; verify the normal path stays under one second.

## 4. Signals and mining

- [ ] 4.1 Implement the signal rule table from digests and run records; verify each signal type on a fixture and a clean session gives none.
- [ ] 4.2 Implement `factory signals mine` with the per-run cap and de-duplication; verify two same failures give one case with two sources.
- [ ] 4.3 Verify the miner makes no model call and no network call.

## 5. Review and approval

- [ ] 5.1 Implement `factory signals review`, `approve` and `reject`; verify an approved case loads in `factory eval run` and a rejected case is never proposed again.
- [ ] 5.2 Implement the counts report; verify every rate shows its count and a small sample shows "not enough data".
- [ ] 5.3 Extend `factory doctor` with the hook, the transcript reader and the storage; verify a mostly skipped transcript gives a warning.

## 6. Trial

- [ ] 6.1 Run the hooks over at least 10 real factory tickets; verify the user saw no prompt or delay and `factory signals mine` proposes cases.
- [ ] 6.2 Approve or reject each proposed case; record the approval rate and the counts in `docs/environment.md`.
- [ ] 6.3 Run `openspec validate --strict` and `make check`; archive only after the owner approves.
