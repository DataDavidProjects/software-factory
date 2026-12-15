## ADDED Requirements

### Requirement: Tests and review stages join the pipeline
The system SHALL include the stages tests (after tickets) and review (after gate) in the default pipeline order.

#### Scenario: Default order
- **WHEN** a project uses the default pipeline
- **THEN** the order is plan, tickets, tests, build, gate, review
