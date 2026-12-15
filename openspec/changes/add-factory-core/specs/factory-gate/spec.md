## ADDED Requirements

### Requirement: Deterministic gate
The system SHALL run the configured gate commands in the ticket's worktree and SHALL check that changed files stay inside the ticket's owned files, and SHALL store each command's exit code and output.

#### Scenario: Gate command fails
- **WHEN** a configured command exits non-zero
- **THEN** the ticket returns to build with the command log

#### Scenario: Change outside owned files
- **WHEN** the diff touches a file the ticket does not own
- **THEN** the gate fails and names the file

#### Scenario: Gate passes
- **WHEN** every command exits zero and all changes are in owned files
- **THEN** the ticket is ready for merge approval
