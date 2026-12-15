## ADDED Requirements

### Requirement: Every acceptance criterion has a test
The system SHALL require the tests stage to cover every acceptance criterion of every ticket with at least one acceptance test.

#### Scenario: Uncovered criterion
- **WHEN** a criterion has no matching test reference
- **THEN** the tests check fails and names the ticket and criterion

#### Scenario: Tests written without code
- **WHEN** the tests stage runs
- **THEN** the worker is given the ticket and spec slice only and has no access to the ticket's implementation files
