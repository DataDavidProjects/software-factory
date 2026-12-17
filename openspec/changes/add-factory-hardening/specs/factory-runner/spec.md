## ADDED Requirements

### Requirement: Orca account must be the subscription login
The system SHALL refuse to start a run on the Orca runner when the selected Orca account is not the claude.ai subscription login.

#### Scenario: Orca account is not the subscription login
- **WHEN** the Orca runner is selected and the selected Orca account is not the claude.ai login
- **THEN** the run does not start with Orca and the error names the selected account

### Requirement: Optional runners behind the same port
The system SHALL provide Orca workers and `claude --bg` sessions as optional adapters behind the runner port, SHALL NOT require either to install, configure or run the factory, and SHALL leave the headless worker baseline unchanged.

#### Scenario: Baseline unchanged
- **WHEN** neither optional adapter is installed
- **THEN** the factory runs exactly as it did before this change

### Requirement: Runner is chosen automatically
The system SHALL read `runner.default` from configuration, where `auto` selects Orca when its CLI is installed and its selected account passes the subscription rule, and otherwise selects the headless worker baseline. A project MAY pin `orca`, `subagents` (the headless worker baseline) or `claude_bg`, and a pinned runner that is unavailable SHALL stop the run with an error and SHALL NOT fall back silently.

#### Scenario: Orca absent
- **WHEN** `runner.default` is `auto` and the `orca` CLI is not installed
- **THEN** the run uses the headless worker baseline and the run record names the runner and the reason

#### Scenario: Orca present and eligible
- **WHEN** `runner.default` is `auto`, the `orca` CLI is installed and the selected account is the claude.ai login
- **THEN** the run uses Orca

#### Scenario: Orca present but account not eligible
- **WHEN** `runner.default` is `auto`, Orca is installed and its selected account is not the claude.ai login
- **THEN** the run uses the headless worker baseline and the run record states that Orca was skipped and why

#### Scenario: Pinned runner unavailable
- **WHEN** a project pins `orca` and the `orca` CLI is not installed
- **THEN** the run does not start and the error names the pinned runner

### Requirement: Every adapter meets the same contract
The system SHALL give every runner adapter the same observable behaviour for dependencies, one worktree per ticket, limits, gates, stop, retry and release, and SHALL implement any feature the underlying tool lacks inside the factory. The run report SHALL name the runner used and the features supplied by the factory.

#### Scenario: Decision gate without native support
- **WHEN** a runner has no native decision gate
- **THEN** the factory holds the gate in the run record, starts no dependent worker until a person resolves it, and behaves as it does on Orca

#### Scenario: Same stages on every runner
- **WHEN** the walking skeleton runs on the baseline and on Orca
- **THEN** the same stage checks pass on both and only the report's runner field differs

### Requirement: Orca workers are ended and released like any other
The system SHALL end an Orca worker with its stop command only, SHALL never use its abandon command, and SHALL release the worker after it settles.

#### Scenario: Abandon is never called
- **WHEN** any code path ends an Orca worker
- **THEN** it uses the stop command and the adapter exposes no abandon operation
