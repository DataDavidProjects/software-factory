## ADDED Requirements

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
