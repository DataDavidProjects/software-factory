# factory-run-record Specification

## Purpose
Define the per-run state, records and report that make a run auditable.

## Requirements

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
