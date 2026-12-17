# factory-ticket-contract Specification

## Purpose
Define the ticket format and the rules every ticket must satisfy.

## Requirements

### Requirement: Ticket format
The system SHALL represent each ticket as a file with an identifier, title, acceptance criteria, owned files, dependencies, a spec reference and a model override that may be empty.

#### Scenario: Valid ticket
- **WHEN** a ticket file has all required fields
- **THEN** the system accepts it

#### Scenario: Missing acceptance criteria
- **WHEN** a ticket has no acceptance criteria
- **THEN** the tickets check fails and names the ticket

### Requirement: Ticket size limit
The system SHALL reject a ticket with more than five acceptance criteria and SHALL name the criteria that make a split natural.

#### Scenario: Ticket too large
- **WHEN** a ticket has six acceptance criteria
- **THEN** the tickets check fails and asks for a split

### Requirement: Owned files do not overlap
The system SHALL reject a ticket set in which two tickets that can run at the same time own the same file or directory.

#### Scenario: Overlap between parallel tickets
- **WHEN** two tickets with no dependency path between them both own `src/auth/`
- **THEN** the tickets check fails and names both tickets and the path

#### Scenario: Overlap between dependent tickets
- **WHEN** two tickets own the same file but one depends on the other
- **THEN** the system accepts the set

### Requirement: Dependencies form a graph without cycles
The system SHALL reject a ticket set whose dependencies reference unknown tickets or contain a cycle.

#### Scenario: Cycle
- **WHEN** ticket A depends on B and B depends on A
- **THEN** the tickets check fails and lists the cycle

#### Scenario: Unknown dependency
- **WHEN** a ticket depends on an identifier that does not exist
- **THEN** the tickets check fails and names the identifier
