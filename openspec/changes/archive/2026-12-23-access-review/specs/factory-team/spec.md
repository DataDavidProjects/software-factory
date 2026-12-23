## ADDED Requirements

### Requirement: One access review, only when needed
The system SHALL run one access reviewer after the build, only for a slice that touches permissions, personal data, admin, deletion or a new service route. The reviewer SHALL call each action as each real caller and write PASS or FAIL on the first line of `review-access.md`.

#### Scenario: Forbidden action works
- **WHEN** a caller without rights completes a forbidden action
- **THEN** the review is FAIL and the finding is blocking

#### Scenario: Slice without access rules
- **WHEN** a slice touches no permission, personal data, admin, deletion or service route
- **THEN** the flow skips the access review

## REMOVED Requirements

### Requirement: Mutations run once, in code
**Reason**: `dimora` replaced the mutation flow with the access review.
**Migration**: Use the tester's real-caller tests and the access review.

### Requirement: The tally decides the round
**Reason**: There is one reviewer, so there is nothing to tally.
**Migration**: Read the first line of `review-access.md`.
