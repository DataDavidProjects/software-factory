## Purpose

Let each role act only inside its own limits, set by data and enforced by a hook, so the same factory serves any repo.

## ADDED Requirements

### Requirement: Roles are data
The system SHALL read each role from the `roles` table in `factory.yaml`. A role SHALL name its model, its tools, the path patterns it may write, the path patterns it may not read and the command patterns it may not run. The system SHALL refuse a table with an unknown field or an invalid pattern.

#### Scenario: Unknown field
- **WHEN** a role has a field the schema does not define
- **THEN** loading fails and names the role and the field

### Requirement: One guard enforces every role
The system SHALL provide one guard command that reads the tool call on stdin and the role on the command line. It SHALL exit with code 2 and a reason when the call breaks a rule of the role, and with code 0 otherwise. The guard SHALL contain no project names.

#### Scenario: Builder edits a locked test
- **WHEN** the builder role writes a path that matches a locked test pattern
- **THEN** the guard exits with code 2 and the reason names the rule

#### Scenario: Unknown role
- **WHEN** the role name is not in the table
- **THEN** the guard blocks the call

#### Scenario: Unreadable input
- **WHEN** the guard cannot parse its input
- **THEN** the guard blocks the call

### Requirement: Information barriers are rules
The system SHALL express each barrier as a deny-read rule of a role. A role SHALL NOT read a path in its deny-read list through a file tool or through a shell command.

#### Scenario: Tester reads the design
- **WHEN** the tester role reads a path in its deny-read list
- **THEN** the guard blocks the read

#### Scenario: Reviewer reads another verdict
- **WHEN** a reviewer role runs a command that names another reviewer's verdict path
- **THEN** the guard blocks the command

### Requirement: Blocks are recorded
The system SHALL append each block to the signals log as a `wall_block` event with the role, the tool and the rule. A failed write of the log SHALL NOT change the block.

#### Scenario: Block logged
- **WHEN** the guard blocks a call
- **THEN** one `wall_block` event exists with the role and the rule name

### Requirement: Default profiles share one shape
The system SHALL ship profiles for planner, tester, builder, reviewer, refactorer and retro. Each profile SHALL be a YAML prompt with inputs, work, rules and report, and SHALL name no project, tool or stack.

#### Scenario: Project name in a profile
- **WHEN** a shipped profile contains a project-specific name
- **THEN** the repository hygiene check fails

### Requirement: Retro proposes and never edits
The retro role SHALL write a report and a `proposals.json`. Each proposal SHALL name its target, the file, the problem, the evidence it opened, the exact change, the expected effect, the risk and the priority. A proposal without evidence SHALL be rejected on load. The retro role SHALL NOT write any other file.

#### Scenario: No evidence
- **WHEN** a proposal has an empty evidence list
- **THEN** loading `proposals.json` fails and names the proposal

#### Scenario: Retro edits a role file
- **WHEN** the retro role writes a role file
- **THEN** the guard blocks the write
