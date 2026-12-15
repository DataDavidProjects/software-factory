## ADDED Requirements

### Requirement: Rework cycles are bounded
The system SHALL bound review reject-and-rework cycles per ticket, stage re-entries per run, spikes per increment and gate-hook blocks per worker.

#### Scenario: Review ping-pong
- **WHEN** a reviewer rejects a ticket more times than `max_review_rounds`
- **THEN** the ticket is escalated with every verdict attached

#### Scenario: Stage re-entry
- **WHEN** a stage is entered more than `max_stage_reentries` times in one run
- **THEN** the run pauses and records the stage

#### Scenario: Gate hook blocks repeatedly
- **WHEN** the gate hook has blocked one worker's completion `max_gate_blocks_per_worker` times
- **THEN** the worker is stopped and the ticket is escalated, before the platform's own continuation cap is reached

#### Scenario: Threshold changed in configuration
- **WHEN** a project lowers `max_review_rounds` in `factory.yaml`
- **THEN** the next run escalates at the lower count with no code change

### Requirement: Silent workers are stopped
The system SHALL stop a worker that emits no event for the configured stall time, SHALL mark it lost and never passed, and SHALL record the stop.

#### Scenario: Stalled worker
- **WHEN** a worker has produced no event for `stall_minutes`
- **THEN** it is stopped, recorded as lost, and its ticket follows the retry and escalation rules
