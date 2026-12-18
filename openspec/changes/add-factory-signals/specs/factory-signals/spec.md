## Purpose

Record what happens in factory runs, locally and without a model call, so the factory can learn from real use. The user is never asked for anything.

## ADDED Requirements

### Requirement: Only factory runs are recorded
The system SHALL record only sessions that run in a factory ticket worktree. A hook SHALL exit at once, and write nothing, in any other session.

#### Scenario: Ordinary session
- **WHEN** a user works in a session that is not in a factory ticket worktree
- **THEN** no hook writes any file

#### Scenario: Factory worker
- **WHEN** a headless worker runs in the worktree of ticket `T-001` of a change
- **THEN** the hooks record that session under that change and ticket

### Requirement: Recording never interrupts the user
The system SHALL record signals from hooks that run as local commands. A hook SHALL NOT call a model, SHALL NOT ask the user a question, SHALL NOT block a tool call and SHALL NOT add text to the conversation.

#### Scenario: Normal session
- **WHEN** a factory run is in progress
- **THEN** the user sees no prompt, no message and no delay caused by recording

#### Scenario: Recording fails
- **WHEN** a hook cannot write its file
- **THEN** the hook exits with code 0 and the session continues

### Requirement: Recording runs on the subscription only
The system SHALL refuse to record or mine when `ANTHROPIC_API_KEY` or any variable in `forbid_env` is set, and SHALL use no network call.

#### Scenario: API key present
- **WHEN** a signals command starts with `ANTHROPIC_API_KEY` set
- **THEN** the command exits with the variable name and writes nothing

### Requirement: A session digest is kept
The system SHALL write one digest per session at the end of the session. The digest SHALL hold the change, the ticket, the tool names with their exit status, the gate results, the files changed and the final diff statistics. It SHALL NOT hold the full text of files or of tool output.

#### Scenario: Session ends
- **WHEN** a session ends
- **THEN** one digest file exists under `.factory/feedback/sessions/` and names the session, the model and the time

#### Scenario: Transcript removed
- **WHEN** the original transcript is deleted later
- **THEN** the digest still gives the miner what it needs

### Requirement: Secrets and personal data are removed before storage
The system SHALL redact secrets, email addresses, home-directory paths and values of environment variables before any text reaches the disk.

#### Scenario: Command holds a token
- **WHEN** a recorded tool command contains an API token
- **THEN** the stored digest holds a placeholder and not the token

#### Scenario: Redaction cannot run
- **WHEN** the redaction step raises an error
- **THEN** the system stores nothing for that event

### Requirement: Data stays local and can be erased
The system SHALL store data only under `.factory/feedback/`, SHALL add that folder to the git ignore rules, and SHALL provide a command that deletes it.

#### Scenario: Erase
- **WHEN** the user runs `factory signals purge`
- **THEN** the folder is empty and the command prints the number of files it removed

### Requirement: Unknown transcript lines are tolerated
The system SHALL skip a transcript line it does not understand and SHALL count the skipped lines in the digest.

#### Scenario: New transcript field
- **WHEN** a transcript line has an unknown type
- **THEN** the digest is still written and shows the skipped count
