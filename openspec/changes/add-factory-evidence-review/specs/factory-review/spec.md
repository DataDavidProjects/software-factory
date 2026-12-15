## ADDED Requirements

### Requirement: Three review outcomes
The system SHALL require the reviewer to return exactly one of `approve`, `reject` or `escalate`, with a reason for each.

#### Scenario: Reject returns to build
- **WHEN** the reviewer returns `reject` with notes
- **THEN** the notes are given to the next build attempt for that ticket

#### Scenario: Escalate goes to a person
- **WHEN** the reviewer returns `escalate`
- **THEN** the ticket stops and waits for a person

#### Scenario: Invalid verdict
- **WHEN** the reviewer output is not one of the three outcomes
- **THEN** the system treats it as an escalate and records the invalid output

### Requirement: Reviewer never overrides the gate
The system SHALL NOT let a model verdict approve a ticket whose gate failed.

#### Scenario: Reviewer approves a failing ticket
- **WHEN** a verdict file says approve but the gate record says fail
- **THEN** the ticket status is gate-failed

### Requirement: Reviewer is independent and context-limited
The system SHALL start the reviewer in a fresh session with its own configured model and SHALL give it the ticket, the spec slice, the acceptance tests, the diff and the gate log only, never the builder's notes.

#### Scenario: Fresh reviewer
- **WHEN** the review stage starts
- **THEN** the reviewer has no access to the build worker's conversation or notes

### Requirement: Hidden scenarios
The system SHALL store a small set of acceptance scenarios outside the builder's reachable files, run them only in the gate, and tell the builder which requirement failed without revealing the scenario.

#### Scenario: Hidden scenario fails
- **WHEN** a hidden scenario fails
- **THEN** the builder receives the failed requirement and the observed result, not the scenario text

### Requirement: Agents cannot weaken their own checks
The system SHALL fail the gate when a diff deletes or skips tests, relaxes lint or type settings, or edits CI or the factory configuration.

#### Scenario: Test skipped to pass
- **WHEN** a build diff adds a skip marker to an existing test
- **THEN** the gate fails and names the file
