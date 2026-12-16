## ADDED Requirements

### Requirement: Eval settings are configuration
The system SHALL read eval settings from an `evals` block in `factory.yaml`, SHALL validate it when the file loads, and SHALL report the eval dependencies in `factory doctor`.

#### Scenario: Invalid eval setting
- **WHEN** `evals.judge.model` is missing or `evals.max_judge_calls` is not a positive integer
- **THEN** loading fails and names the key

#### Scenario: Eval dependency missing
- **WHEN** the eval libraries are not installed
- **THEN** `factory doctor` reports it as information and the rest of the factory still runs
