# Spec Delta

## ADDED Requirements

### Requirement: Changes are checked when a role ends
The system SHALL compare the files with their state at the start of the role. It SHALL send the role back once with the list of changes outside its limits. It SHALL log an open breach if a change remains, and SHALL NOT revert a file itself.

#### Scenario: Write through a script
- **WHEN** the builder changes a test through a script and ends
- **THEN** the role gets the path and the reason and continues

#### Scenario: Breach stays
- **WHEN** the role ends again and the change is still there
- **THEN** the role stops and one `wall_breach_open` event is logged

#### Scenario: Role closes a ticket
- **WHEN** a role sets a ticket to `built` or `done`
- **THEN** the change is a breach

### Requirement: A broken role table blocks the roles
The system SHALL block each guarded call of a factory role when the role table does not load. It SHALL NOT block the main session.

#### Scenario: Syntax error in the override
- **WHEN** `.factory/roles.json` is not valid JSON and the builder edits a file
- **THEN** the call is blocked and the reason names the role table

### Requirement: A role gets its approved lessons
The system SHALL give a role the text of `.factory/lessons/<role>.md` each time the role starts. Only the improver SHALL write that folder.

#### Scenario: Lesson for the builder
- **WHEN** a lesson file for the builder exists and the builder starts
- **THEN** the builder gets the lesson and other roles do not

## MODIFIED Requirements

### Requirement: Retro proposals carry evidence
The retro role SHALL write only `findings.json` and `retro.md`, and the proposer SHALL write only `proposals.json`, in `.factory/retros/<id>/`. Each proposal SHALL link to a finding that lists its evidence.

#### Scenario: Retro writes another file
- **WHEN** the retro role writes a path other than its two outputs
- **THEN** the guard blocks the write
