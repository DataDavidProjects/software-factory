## ADDED Requirements

### Requirement: Wish and confidence stages join the pipeline
The system SHALL include the stages wish (first) and confidence (after plan) in the default pipeline order.

#### Scenario: Default order
- **WHEN** a project uses the default pipeline
- **THEN** the order is wish, plan, confidence, tickets, tests, build, gate, review
