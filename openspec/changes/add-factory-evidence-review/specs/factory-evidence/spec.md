## ADDED Requirements

### Requirement: Factory-run checks are the only evidence
The system SHALL run the configured gate commands itself in the ticket worktree and store the command, exit code, output and time, and SHALL ignore any agent statement of success that has no matching stored record.

#### Scenario: Agent claims tests pass
- **WHEN** a build result says tests pass and the stored gate record shows a failure
- **THEN** the ticket is gate-failed and the claim is recorded as unsupported

### Requirement: Behaviour is exercised, not read
The system SHALL start the application for a ticket with observable behaviour and execute each acceptance scenario against it, storing the output, response or screenshot.

#### Scenario: Scenario run against running app
- **WHEN** a ticket has an acceptance scenario for a page
- **THEN** the verifier starts the app, performs the scenario and stores the observed result

#### Scenario: App fails to start
- **WHEN** the application does not start
- **THEN** the ticket fails with the start log and no review runs

### Requirement: Independent verification
The system SHALL run the verifier and the reviewer in fresh sessions that did not write the code and have no access to the builder's notes.

#### Scenario: Builder notes withheld
- **WHEN** the verifier starts
- **THEN** its inputs exclude the builder's transcript and result notes

### Requirement: Tests must be able to fail
The system SHALL run the new tests against the code before the change and require them to fail, then after the change and require them to pass.

#### Scenario: Test passes both ways
- **WHEN** a new test passes against the code before the change
- **THEN** the gate fails and names the test as non-discriminating

### Requirement: Mutation spot check
The system SHALL, for a sample of changed functions, alter a condition and require at least one test to fail, and SHALL report surviving alterations to the reviewer.

#### Scenario: Surviving mutation
- **WHEN** an altered condition leaves all tests passing
- **THEN** the gate report lists the function and the reviewer sees it

### Requirement: Flaky results are not passes
The system SHALL rerun a failed or suspicious check once and SHALL report a different result as flaky, not as passed.

#### Scenario: Different result on rerun
- **WHEN** a command fails then passes on rerun
- **THEN** the record marks it flaky and the ticket does not count it as passed

### Requirement: Done requires evidence
The system SHALL mark a ticket done only when the stored gate record, the scenario output and an approving verdict all exist.

#### Scenario: Missing scenario output
- **WHEN** a ticket has an approving verdict but no stored scenario output
- **THEN** the ticket is not done
