# factory-team Specification

## Purpose
Run a change as a small team of roles, each limited by a hook, with a person at the gates.

## Requirements

### Requirement: Roles are limited by a table
The system SHALL read each role's write, read and shell limits from `roles.json`, and SHALL merge a project override from `.factory/roles.json`. It SHALL refuse a table with an unknown field or an unknown pattern name.

#### Scenario: Unknown pattern
- **WHEN** a role names a pattern that the table does not define
- **THEN** loading fails and names the pattern

### Requirement: One guard hook blocks a call that breaks a limit
The system SHALL run a `PreToolUse` hook for file tools and the shell. It SHALL exit with code 2 and a reason when the calling subagent breaks a limit of its role. It SHALL NOT block the main session, an agent that is not in the table, or a call it cannot read.

#### Scenario: Builder edits a test
- **WHEN** the builder subagent edits a file that matches the tests pattern
- **THEN** the call is blocked and the reason is returned to the subagent

#### Scenario: Main session
- **WHEN** the main session edits any file
- **THEN** the hook allows the call

### Requirement: Information barriers
The system SHALL stop the tester from reading `design.md` and a reviewer from reading any verdict file, through file tools and through the shell.

#### Scenario: Reviewer reads a verdict
- **WHEN** a reviewer runs a command that names a path under `verdicts/`
- **THEN** the command is blocked

### Requirement: Events are logged
The system SHALL append a role start, a role stop and each block to `.factory/events.jsonl`. A failed write SHALL NOT change a decision.

#### Scenario: Block logged
- **WHEN** the guard blocks a call
- **THEN** one `wall_block` event holds the role, the tool and the reason

### Requirement: The flow has two human gates
The `/factory:slice` skill SHALL stop for the user after the brief and after the refactor. It SHALL run the retro only after the user says the slice is solid, and SHALL apply no proposal without the user's decision.

#### Scenario: Retro proposals
- **WHEN** the retro role ends
- **THEN** the skill shows `proposals.json` and changes nothing

### Requirement: Retro proposals carry evidence
The retro role SHALL write only `retro.md` and `proposals.json`. Each proposal SHALL list the evidence it opened and quote the old and new line of any prompt change.

#### Scenario: Retro writes another file
- **WHEN** the retro role writes a path other than its two outputs
- **THEN** the guard blocks the write
