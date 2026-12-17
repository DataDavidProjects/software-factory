# factory-loop-guard Specification

## Purpose
Define the guards that stop a run that repeats failures or escalates too often.

## Requirements

### Requirement: Guards are configured rules
The system SHALL implement each loop guard as a named rule that reads its threshold from configuration, SHALL evaluate the full rule table after every event, and SHALL hold no threshold as a literal in code.

#### Scenario: Threshold changed in configuration
- **WHEN** a project lowers `repeat_failure_threshold` in `factory.yaml`
- **THEN** the next run escalates at the lower count with no code change

### Requirement: Repeating failures are not retried
The system SHALL compare the failing command and a hash of its output across retries and SHALL escalate a ticket instead of retrying when the same failure repeats the configured number of times.

#### Scenario: Same failure twice
- **WHEN** a ticket fails the same gate command with the same output hash twice
- **THEN** the ticket is escalated to a person and no third attempt starts

### Requirement: Circuit breaker
The system SHALL stop the whole run and require a person when the configured number of consecutive tickets have been escalated.

#### Scenario: Breaker trips
- **WHEN** the configured number of consecutive tickets end escalated
- **THEN** the run stops, no new worker starts, and the record names the tickets

### Requirement: Guards never end silently
The system SHALL end every guard in an escalated, paused or stopped state with a record, and SHALL NOT resume a paused run on a timer.

#### Scenario: Paused run waits
- **WHEN** a run is paused by a guard
- **THEN** it stays paused until a person resumes, changes a limit or stops it
