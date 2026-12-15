## 1. Package foundation

- [ ] 1.1 Add the ports-and-adapters directories and `wiring.py` as the only composition root on top of the plugin shell from `add-factory-plugin`; verify Ruff and mypy still pass and no module outside `wiring.py` imports a concrete adapter.
- [ ] 1.2 Add immutable domain types for stages, tickets, verdicts, gate results, run state and dispatch records; verify unit tests cover valid construction and every rejected invalid state.
- [ ] 1.3 Add the ICM stage templates (`CONTEXT.md`, shared references) and the init step that copies them; verify the link check passes on a fresh init and fails when an input is renamed.
- [ ] 1.4 Add the prompt loader and one YAML file per stage prompt with placeholders; verify a missing placeholder and an unknown placeholder both fail loudly.
- [ ] 1.5 Add the layered configuration loader with shipped defaults (including every limit), project and per-stage overrides and unknown-key rejection; verify no limit, model id or command is a literal in code; verify partial overrides keep defaults.

## 2. State and pipeline rules

- [ ] 2.1 Implement the run store for `.factory/<change-id>/`, `run.json` and `check.md` files with atomic writes; verify an interrupted write leaves the previous state intact.
- [ ] 2.2 Implement status derived from files only (missing, running, passed, failed); verify a deleted stage folder changes the reported status with no other state.
- [ ] 2.3 Implement the stage order rules and refusal to skip; verify each skip attempt is refused with the missing stage named.
- [ ] 2.4 Implement the plan check using `openspec validate --strict` through a spec-tool port; verify a valid and an invalid change give pass and fail.
- [ ] 2.5 Implement the human approval gate after the plan, with stored rejection notes; verify no tickets worker starts before approval.

## 3. Ticket contract

- [ ] 3.1 Implement the ticket file parser and writer with required fields; verify a missing acceptance criterion fails the check.
- [ ] 3.2 Implement the dependency graph check for unknown references and cycles; verify the cycle is listed in the message.
- [ ] 3.3 Implement the owned-file overlap check for tickets that can run in parallel, including directory prefixes; verify dependent tickets may overlap and parallel ones may not.
- [ ] 3.4 Implement the ticket size cap of five acceptance criteria and the file limit; verify a ticket with six criteria fails the tickets check and asks for a split.
- [ ] 3.5 Implement the file tracker adapter, and a Jira or Linear tracker adapter behind the same port only if requested; verify the file tracker round trip.

## 4. Orca runner

- [ ] 4.1 Implement the Orca adapter from the commands recorded in M0.4, with typed parsing of receipts and stop reasons; verify against the installed Orca CLI, with offline fixtures for failure shapes.
- [ ] 4.2 Implement the agent port and the Claude adapter with its model alias table; verify an unknown alias or an agent without an adapter fails before any worker starts.
- [ ] 4.3 Build the task graph from the ticket set with dependencies and per-stage model and effort; verify the commands produced for a three-ticket example.
- [ ] 4.4 Implement one child worktree per build ticket and the parallel worker cap; verify no two workers share a worktree and the cap holds with ten ready tickets.
- [ ] 4.5 Implement the retry cap, the lost-worker handling and the escalate path; verify a lost worker is never marked passed and is not retried unless exit is confirmed.
- [ ] 4.6 Implement the limit enforcement for turns, minutes and the optional budget estimate with the `paused` state, resume and stop; verify a limit change in configuration changes behavior without a code change, and a paused run starts no new worker.
- [ ] 4.7 Implement the loop-guard rule table (repeat failure, review ping-pong, stage re-entry, spike loop, gate-block cap, stall, circuit breaker) with every threshold from configuration; verify each guard escalates, pauses or stops with a record and none retries silently.
- [ ] 4.8 Implement the merge-approval gate; verify nothing is merged, pushed or deployed by any command.

## 5. Deterministic gate

- [ ] 5.1 Implement the deterministic gate: configured commands run in the ticket worktree and the owned-files diff check; verify a failing command and a stray file each return the ticket to build.

## 6. Records and report

- [ ] 6.1 Implement the append-only dispatch and verdict records as versioned JSON lines with relative paths only; verify no absolute path or secret can be written.
- [ ] 6.2 Implement the per-change report with counts and wall time per stage and ticket; verify against a recorded fixture run.
- [ ] 6.3 Implement typed events, per-dispatch metrics with null for unavailable tokens and cost, and `factory status` derived from the record; verify a fixture run shows each ticket's last event and that a missing cost stays null.
- [ ] 6.4 Implement the optional exporter port, off by default; verify no event leaves the machine without it.

## 7. Install and plugin

- [ ] 7.1 Implement `factory init` (idempotent) and `factory doctor`; verify a second init changes nothing and a missing CLI is reported.
- [ ] 7.2 Write one thin skill per stage and one agent per role with its model in frontmatter, plus the plugin-level `TaskCompleted` and `SubagentStop` hooks that call `factory gate`; verify the skills hold no stage rules of their own and a worker claiming done with a failing test is blocked.

## 8. Walking-skeleton trial

- [ ] 8.1 Run the walking skeleton (plan, tickets, build, gate, both human gates) on one small change in a scratch repository with real Orca workers; verify every stage check and the run report.
- [ ] 8.2 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
