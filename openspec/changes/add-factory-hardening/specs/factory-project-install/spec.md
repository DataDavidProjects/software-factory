## ADDED Requirements

### Requirement: Doctor reports the optional runners
The system SHALL make `factory doctor` report whether Orca is installed, whether its selected account is the claude.ai subscription login, and which runner `auto` would pick, and SHALL NOT treat a missing Orca CLI as a failure.

#### Scenario: Orca not installed
- **WHEN** the `orca` CLI is not installed and the runner is `auto`
- **THEN** doctor reports the runner as the headless worker baseline (`subagents` in the config), is not a failure, and the run command starts normally

#### Scenario: Orca installed but ineligible
- **WHEN** Orca is installed and its selected account is not the claude.ai login
- **THEN** doctor reports why Orca would be skipped and names the baseline as the runner
