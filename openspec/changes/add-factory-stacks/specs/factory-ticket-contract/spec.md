## ADDED Requirements

### Requirement: A ticket names or derives its stack
The system SHALL accept an optional `stack` front-matter field on a ticket, SHALL otherwise derive the stack from the stack whose `owns` globs match every owned file, and SHALL fail the ticket check when the name is unknown, when the owned files match two stacks, or when stacks are declared and the files match none and the ticket does not say `generic`.

#### Scenario: Derived stack
- **WHEN** every owned file matches the `fastapi-service` globs and the ticket has no `stack`
- **THEN** the ticket belongs to `fastapi-service`

#### Scenario: Ticket spans stacks
- **WHEN** one owned file matches `fastapi-service` and another matches `nextjs-app`
- **THEN** the ticket check fails, names both stacks and tells the author to split the ticket

#### Scenario: Unknown stack
- **WHEN** a ticket says `stack: rust-cli` and no such stack is declared
- **THEN** the ticket check fails and lists the declared stacks
