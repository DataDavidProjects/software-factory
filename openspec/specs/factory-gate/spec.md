# factory-gate Specification

## Purpose
Define the deterministic gate that decides whether a ticket passes.

## Requirements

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

### Requirement: Done is enforced by hooks
The system SHALL ship plugin-level `TaskCompleted` and `SubagentStop` hooks that run `factory gate` and block completion with the reason when it fails.

#### Scenario: Worker claims done with a failing test
- **WHEN** a worker reports a ticket complete and the gate fails
- **THEN** the hook blocks completion and returns the failing command and output
