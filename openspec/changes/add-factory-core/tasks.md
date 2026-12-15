## 1. Plugin shell (first)

- [ ] 1.1 Create the repository as marketplace plus plugin (`.claude-plugin/marketplace.json`, `plugins/factory/.claude-plugin/plugin.json` at 0.1.0 with `engines`), one skill and a `bin/factory` that prints its version through `uv run --script`; verify `claude plugin validate --strict` passes and the command runs from a scratch repository.
- [ ] 1.2 Add `factory init`, `factory doctor` and a no-op `factory upgrade`; verify in a scratch copy of an existing repository that only `factory.yaml`, `.factory/`, one `AGENTS.md` line and the `.claude/settings.json` marketplace entries are added.
- [ ] 1.3 Add the version pin and schema version to `factory.yaml`, the `SessionStart` schema reminder and the compatibility check; verify an out-of-range plugin stops a command.
- [ ] 1.4 Add the release pipeline as a local script and a CI workflow file: plugin validate, type check, lint, tests, OpenSpec validation, version-drift audit, hygiene check, then tag and changelog; verify a failing check blocks the tag and a seeded `/Users/<name>/` path fails the hygiene check.
- [ ] 1.5 Add the first behavior eval suite with `claude plugin eval` (the plan skill triggers; a stage skill does not trigger on an unrelated prompt) with a threshold and cost cap; verify the exit code gates the release.
- [ ] 1.6 After the owner approves creating the public repository, push and release 0.1.0, install it into two scratch repositories, release 0.1.1, move each pin and run `factory upgrade`; verify the migration is shown, confirmed and applied, declining changes nothing, and moving the pin back rolls back.
- [ ] 1.7 In a second scratch clone, verify what a teammate sees with only the committed settings (marketplace registered, plugin install command reminded); record the result and keep the reminder path if auto-install is partial.

## 2. Package foundation

- [ ] 2.1 Add the ports-and-adapters directories and `wiring.py` as the only composition root on top of the plugin shell from group 1; verify Ruff and mypy still pass and no module outside `wiring.py` imports a concrete adapter.
- [ ] 2.2 Add immutable domain types for stages, tickets, verdicts, gate results, run state and dispatch records; verify unit tests cover valid construction and every rejected invalid state.
- [ ] 2.3 Add the ICM stage templates (`CONTEXT.md`, shared references) and the init step that copies them; verify the link check passes on a fresh init and fails when an input is renamed.
- [ ] 2.4 Add the prompt loader and one YAML file per stage prompt with placeholders; verify a missing placeholder and an unknown placeholder both fail loudly.
- [ ] 2.5 Add the layered configuration loader with shipped defaults, project overrides and unknown-key rejection; verify partial overrides keep defaults.

## 3. State and pipeline rules

- [ ] 3.1 Implement the run store for `.factory/<change-id>/`, `run.json` and `check.md` files with atomic writes; verify an interrupted write leaves the previous state intact.
- [ ] 3.2 Implement status derived from files only (missing, running, passed, failed); verify a deleted stage folder changes the reported status with no other state.
- [ ] 3.3 Implement the stage order rules and refusal to skip; verify each skip attempt is refused with the missing stage named.
- [ ] 3.4 Implement the plan check using `openspec validate --strict` through a spec-tool port; verify a valid and an invalid change give pass and fail.
- [ ] 3.5 Implement the human approval gate after the plan, with stored rejection notes; verify no tickets worker starts before approval.

## 4. Ticket contract

- [ ] 4.1 Implement the ticket file parser and writer with required fields; verify a missing acceptance criterion fails the check.
- [ ] 4.2 Implement the dependency graph check for unknown references and cycles; verify the cycle is listed in the message.
- [ ] 4.3 Implement the owned-file overlap check for tickets that can run in parallel, including directory prefixes; verify dependent tickets may overlap and parallel ones may not.
- [ ] 4.4 Implement the ticket size cap of five acceptance criteria and the file limit; verify a ticket with six criteria fails the tickets check and asks for a split.
- [ ] 4.5 Implement the file tracker adapter, and a Jira or Linear tracker adapter behind the same port only if requested; verify the file tracker round trip.

## 5. Orca runner

- [ ] 5.1 Implement the Orca adapter from the commands recorded in 1.4, with typed parsing of receipts and stop reasons; verify against the installed Orca CLI, with offline fixtures for failure shapes.
- [ ] 5.2 Implement the agent port and the Claude adapter with its model alias table; verify an unknown alias or an agent without an adapter fails before any worker starts.
- [ ] 5.3 Build the task graph from the ticket set with dependencies and per-stage model and effort; verify the commands produced for a three-ticket example.
- [ ] 5.4 Implement one child worktree per build ticket and the parallel worker cap; verify no two workers share a worktree and the cap holds with ten ready tickets.
- [ ] 5.5 Implement the retry cap, the lost-worker handling and the escalate path; verify a lost worker is never marked passed and is not retried unless exit is confirmed.
- [ ] 5.6 Implement the merge-approval gate; verify nothing is merged, pushed or deployed by any command.

## 6. Deterministic gate

- [ ] 6.1 Implement the deterministic gate: configured commands run in the ticket worktree and the owned-files diff check; verify a failing command and a stray file each return the ticket to build.

## 7. Records and report

- [ ] 7.1 Implement the append-only dispatch and verdict records as versioned JSON lines with relative paths only; verify no absolute path or secret can be written.
- [ ] 7.2 Implement the per-change report with counts and wall time per stage and ticket; verify against a recorded fixture run.

## 8. Install and plugin

- [ ] 8.1 Implement `factory init` (idempotent) and `factory doctor`; verify a second init changes nothing and a missing CLI is reported.
- [ ] 8.2 Write one thin skill per stage and one agent per role with its model in frontmatter, plus the plugin-level `TaskCompleted` and `SubagentStop` hooks that call `factory gate`; verify the skills hold no stage rules of their own and a worker claiming done with a failing test is blocked.
- [ ] 8.3 Document installation, pinning, upgrading and rollback; no remote is created or pushed without the owner's approval.

## 9. Walking-skeleton trial

- [ ] 9.1 Run the walking skeleton (plan, tickets, build, gate, both human gates) on one small change in a scratch repository with real Orca workers; verify every stage check and the run report.
- [ ] 9.2 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
