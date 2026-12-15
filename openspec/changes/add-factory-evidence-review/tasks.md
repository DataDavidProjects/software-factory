## 1. Tests stage

- [ ] 1.1 Implement the test coverage check that every acceptance criterion has a test reference; verify the uncovered criterion is named.

## 2. Evidence

- [ ] 2.1 Make the gate store command, exit code, output and time for every run, and ignore agent success claims without a matching record; verify a false claim is rejected.
- [ ] 2.2 Implement the fail-before, pass-after test check; verify a test that passes both ways fails the gate.
- [ ] 2.3 Implement the scenario runner that starts the app and executes acceptance scenarios, storing output; verify an app that does not start fails the ticket.
- [ ] 2.4 Implement the mutation spot check for a small sample of changed functions; verify a surviving mutation reaches the reviewer.
- [ ] 2.5 Implement flaky detection by one rerun; verify a pass after a fail is marked flaky.
- [ ] 2.6 Implement the verifier as a fresh session with no builder notes; verify its inputs by listing them.

## 3. Review

- [ ] 3.1 Implement the reviewer prompt and the three-outcome verdict parser, treating invalid output as escalate; verify each outcome and the invalid case.
- [ ] 3.2 Implement the rule that a model verdict never overrides a failed gate; verify the conflicting-files case gives gate-failed.
- [ ] 3.3 Implement reject notes flowing into the next build attempt; verify the retry prompt contains them and the retry counter increments.
- [ ] 3.4 Build a small calibration set of known-good and known-bad tickets and run the reviewer on it before first use; record its false-approve rate and set the escalate threshold from it.

## 4. Trial

- [ ] 4.1 Seed a ticket with a false success claim, a test that passes both ways and a skipped test; verify the gate and review catch each and that a correct ticket is approved.
- [ ] 4.2 Run `openspec validate --strict`, the full `make check`, and archive the change only after the owner approves.
