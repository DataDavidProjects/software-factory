## 1. Package foundation

- [ ] 1.1 Add the ports-and-adapters directories and `wiring.py` as the only composition root on top of the plugin shell from `add-factory-plugin`; verify Ruff and mypy still pass and no module outside `wiring.py` imports a concrete adapter.
- [ ] 1.2 Add immutable domain types for stages, tickets, verdicts, gate results, run state and dispatch records; verify unit tests cover valid construction and every rejected invalid state.
- [ ] 1.3 Add the ICM stage templates (`CONTEXT.md`, shared references) and the init step that copies them; verify the link check passes on a fresh init and fails when an input is renamed.
- [ ] 1.4 Add the prompt loader and one YAML file per stage prompt with placeholders; verify a missing placeholder and an unknown placeholder both fail loudly.
- [ ] 1.6 Add role profiles (model, effort, skills, context) with defaults per stage and per-stage additions from `factory.yaml`; verify an extra skill reaches only its own stage and an unknown skill fails at load.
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

## 4. Runner

- [ ] 4.0 Implement the subscription guard: refuse to start when an API key variable is present or the runner cannot show the claude.ai login; verify each refusal names the cause.
- [ ] 4.1 Implement the runner port, the shared contract test suite (dependencies, one worktree per ticket, limits, gates, stop, retry, release) and the baseline subagent adapter, with the graph, gates and worktree handling inside the factory; verify a two-ticket graph with a gate passes the contract suite with no Orca installed. On the baseline use `isolation: worktree` for independent tickets, and for a dependent ticket create the worktree with `git worktree add` from the dependency's branch and run an agent without isolation in that directory (proven in M0.20).
- [ ] 4.2 Implement the agent port and the Claude adapter with its model alias table; verify an unknown alias or an agent without an adapter fails before any worker starts.
- [ ] 4.2a Implement the model policy table and one-tier escalation after a failed gate; verify Haiku escalates to Sonnet, Sonnet to Opus, and the top tier escalates to a person.
- [ ] 4.3 Build the task graph from the ticket set with dependencies and per-stage model and effort; verify the commands produced for a three-ticket example, and that a dependent ticket's worktree is created from its dependency's branch (`--base-branch`) and that a ticket with two changed dependency branches is escalated.
- [ ] 4.4 Implement one child worktree per build ticket and the parallel worker cap; verify no two workers share a worktree and the cap holds with ten ready tickets.
- [ ] 4.5 Implement the retry cap, the lost-worker handling and the escalate path; verify a lost worker is never marked passed and is not retried unless exit is confirmed, that a stopped task (`blocked`) is recorded as lost and not as a failed gate, and that a retry uses `--task` with `--retry-of` and links both dispatches.
- [ ] 4.5a Implement worker ending through the stop command only, with a liveness check after it; verify the adapter exposes no abandon operation, and that a worker still `live` after stop pauses the run and asks a person.
- [ ] 4.5c Confirm every stop by polling liveness until `exited` within a configured wait; verify a stop whose process lingers keeps polling and pauses the run on timeout.
- [ ] 4.5b Release each worker after it settles; verify a failed worker is released after its result is recorded and that no settled worker stays live at the end of a run.
- [ ] 4.6 Implement the limit enforcement for turns, minutes and the optional budget estimate with the `paused` state, resume and stop; verify a limit change in configuration changes behavior without a code change, and a paused run starts no new worker.
- [ ] 4.7 Implement the merge-approval gate; verify nothing is merged, pushed or deployed by any command.

## 5. Deterministic gate

- [ ] 5.1 Implement the deterministic gate: configured commands run in the ticket worktree and the owned-files diff check; verify a failing command and a stray file each return the ticket to build.

## 6. Records and report

- [ ] 6.1 Implement the append-only dispatch and verdict records as versioned JSON lines with relative paths only; verify no absolute path or secret can be written.
- [ ] 6.2 Implement the per-change report with counts and wall time per stage and ticket; verify against a recorded fixture run.

## 7. Install and plugin

- [ ] 7.1a Make `factory init` add `.claude/worktrees/` and the factory worktree directory to `.gitignore` and make settled-ticket cleanup remove worktrees and branches; verify a repository with a finished run has no leftover worktree and `git add -A` adds none.
- [ ] 7.1 Implement `factory init` (idempotent) and `factory doctor`; verify a second init changes nothing and a missing CLI is reported.
- [ ] 7.2 Write one thin skill per stage and one agent per role with its model in frontmatter, plus the plugin-level `TaskCompleted` and `SubagentStop` hooks that call `factory gate`; verify the skills hold no stage rules of their own and a worker claiming done with a failing test is blocked.

## 8. Loop guards

- [ ] 8.1 Implement the loop-guard rule table with the repeat-failure and circuit-breaker guards, every threshold from configuration; verify each escalates or stops with a record and none retries silently.
- [ ] 8.2 Implement output normalization before hashing and test it with recorded failures that differ only by timestamps and paths; verify identical failures hash the same.

## 9. Walking-skeleton trial

- [ ] 9.1 Run the walking skeleton (plan, tickets, build, gate, both human gates) on one small change in a scratch repository with no Orca installed; verify every stage check and the run report, and record real token use per ticket and Haiku's pass rate.
- [ ] 9.2 Trip both guards in a scratch repository with a seeded failing ticket and a run of escalated tickets; verify each ends escalated or stopped.
- [ ] 9.3 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
