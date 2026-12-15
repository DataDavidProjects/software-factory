## ADDED Requirements

### Requirement: Every dispatch is recorded
The system SHALL append one record per worker dispatch with stage, ticket, agent, model alias, effort, start and end time, outcome and retry number.

#### Scenario: Retry recorded
- **WHEN** a ticket is retried after a rejection
- **THEN** a new record links to the earlier dispatch and carries the incremented retry number

### Requirement: Records are append-only and portable
The system SHALL store records as versioned JSON lines that are never rewritten and contain no secrets or absolute personal paths.

#### Scenario: No local paths
- **WHEN** a record is written
- **THEN** file references are relative to the repository root

### Requirement: Limit pauses are recorded
The system SHALL append a record whenever a run pauses or resumes because of a limit, naming the limit, its configured value, the observed value and the person's decision.

#### Scenario: Pause and resume
- **WHEN** a run pauses at a limit and a person resumes it
- **THEN** the record holds the pause, the limit, the decision and the resume, in order

### Requirement: Typed events and per-dispatch metrics
The system SHALL record typed events and, for every dispatch, its turns, wall time and exit reason, and SHALL record tokens and cost only when the runner exposes them, leaving them null otherwise.

#### Scenario: Cost not exposed
- **WHEN** the runner reports no token or cost data for a dispatch
- **THEN** those fields are null and the report says the figure is unavailable

### Requirement: Live status from the record
The system SHALL provide `factory status` that derives, from the run record alone, each ticket's stage, worker, elapsed time, last event, retries and limit usage.

#### Scenario: Watching a run
- **WHEN** a person runs `factory status` during a run
- **THEN** it lists every active ticket with its last event and time since that event, and flags any ticket near a limit or guard

### Requirement: Optional exporter
The system SHALL expose an exporter port that is off by default and sends the recorded events to an external backend without changing the record.

#### Scenario: Exporter off
- **WHEN** no exporter is configured
- **THEN** no event leaves the machine

### Requirement: Human decisions are recorded
The system SHALL record each human decision at a gate or escalation with the decision, the reason and the artifact it concerns.

#### Scenario: Decision stored
- **WHEN** a person approves a plan, rejects a plan or answers a worker's question
- **THEN** a record holds the decision, the reason and the related dispatch

### Requirement: Run report
The system SHALL produce a report per change with counts of dispatches, retries, rejections and escalations per stage and the wall time per stage.

#### Scenario: Report after a run
- **WHEN** a run finishes
- **THEN** the report lists those counts per stage and per ticket
