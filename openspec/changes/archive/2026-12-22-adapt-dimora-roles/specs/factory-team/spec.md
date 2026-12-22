## ADDED Requirements

### Requirement: Retro, proposer and improver are separate roles
The retro role SHALL write only facts with evidence. The proposer SHALL turn each finding into a proposal with a metric and a quality guard. The improver SHALL apply only proposals that a person approved, one commit each, and SHALL NOT edit hooks, the role table, tests or specs.

#### Scenario: Unapproved proposal
- **WHEN** a proposal has status proposed
- **THEN** the improver does not apply it

#### Scenario: Improver edits the role table
- **WHEN** the improver writes `roles.json`
- **THEN** the guard blocks the write

### Requirement: Real tokens are logged per role
The system SHALL log the processed tokens, output tokens, model and wall time of each subagent when it stops, counting each message once.

#### Scenario: Subagent stops
- **WHEN** a subagent stops
- **THEN** one `role_end` event holds its tokens and wall time

### Requirement: Mutations run once, in code
The system SHALL apply each distinct mutation patch in a throwaway worktree, run the configured test command, and report killed, survived and unapplied counts. It SHALL fail when a control patch turns a test red or when no control patch exists.

#### Scenario: Surviving mutant
- **WHEN** no test goes red under a patch
- **THEN** the report lists the patch as survived and the run exits with code 1

### Requirement: The tally decides the round
The system SHALL pass a review round only when every reviewer says PASS, no security veto is set and the mutation run is clean.

#### Scenario: Missing verdict
- **WHEN** a reviewer verdict file is missing
- **THEN** the round fails

### Requirement: Shell checks work per command segment
The guard SHALL check each segment of a shell command, split on `;`, `&` and `|`, and SHALL ignore redirects to `/dev/null`. A project SHALL be able to deny command patterns for every role.

#### Scenario: Chained command
- **WHEN** the builder runs `ls tests && echo x > out.txt`
- **THEN** the guard allows it
