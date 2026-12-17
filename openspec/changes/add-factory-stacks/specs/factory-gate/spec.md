## ADDED Requirements

### Requirement: Stack gate commands extend the gate
The system SHALL run the global gate commands and then the gate commands of the ticket's stack in the ticket's worktree, SHALL store each command's exit code and output, and SHALL treat a failing stack command like a failing global command for retries, escalation and failure hashing.

#### Scenario: Stack command fails
- **WHEN** the global gate passes and the stack's lint command fails
- **THEN** the gate fails, the output names the lint command and the failure counts toward the repeat-failure guard

#### Scenario: No stack
- **WHEN** a ticket has no stack
- **THEN** only the global gate commands run
