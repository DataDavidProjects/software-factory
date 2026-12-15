## 1. Optional runners

- [ ] 1.1 Implement the optional Orca adapter from the commands recorded in `docs/environment.md`, with typed parsing of receipts, typed errors and stop reasons; verify it passes the same contract suite as the baseline against the installed Orca CLI, with offline fixtures for failure shapes.
- [ ] 1.2 Start a dependent ticket from its dependency's branch with `--base-branch`, end workers with the stop command only, and release settled workers; verify the adapter exposes no abandon operation and no failed worker stays live.
- [ ] 1.3 Implement the Orca account rule: refuse to run on Orca when the selected account is not the claude.ai login; verify the error names the account.
- [ ] 1.4 Implement the optional `claude --bg` adapter; verify it passes the same contract suite.
- [ ] 1.5 Implement `runner.default: auto` and pinned runners; verify absent Orca, ineligible account, eligible Orca and a pinned-but-missing runner each give the specified result and the run record names the runner and the reason.
- [ ] 1.6 Extend `factory doctor` to report the optional runners as information; verify a missing Orca CLI is not a failure.

## 2. Observability

- [ ] 2.1 Implement typed events, per-dispatch metrics with null for unavailable tokens and cost, and `factory status` derived from the record; verify a fixture run shows each ticket's last event and that a missing cost stays null.
- [ ] 2.2 Implement the optional exporter port, off by default; verify no event leaves the machine without it.

## 3. Remaining loop guards

- [ ] 3.1 Add the review ping-pong, stage re-entry, spike loop and gate-block guards to the rule table with thresholds from configuration; verify each escalates or pauses with a record and none retries silently.
- [ ] 3.2 Add the stall guard that stops a silent worker, confirms it exited, and marks it lost; verify it is never marked passed.

## 4. Trial

- [ ] 4.1 Run the walking skeleton on one small change in a scratch repository once with no Orca and once with Orca; verify the same stage checks pass on both and the report names the runner.
- [ ] 4.2 Trip each new guard with a seeded reviewer reject loop, a stage re-entry and a silent worker; verify each ends escalated, paused or stopped and `factory status` shows it.
- [ ] 4.3 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
