# Spec Delta

## MODIFIED Requirements

### Requirement: The flow has two human gates
The `/factory:slice` skill SHALL stop for the user after the brief on the Standard and Full routes, and SHALL stop at `built` on every route until the user sets `done`. The retro SHALL run per epic or on a trigger, and the skill SHALL apply no proposal without the user's decision.

#### Scenario: Retro proposals
- **WHEN** the retro role ends
- **THEN** the skill shows `proposals.json` and changes nothing

#### Scenario: Ticket not done
- **WHEN** a ticket is `built` and the user has not set `done`
- **THEN** the skill does not merge the branch

#### Scenario: Fast route
- **WHEN** a ticket has the route `fast`
- **THEN** the skill does not ask for approval of a brief

### Requirement: One access review, only when needed
The system SHALL run one access reviewer after the refactor, on every route, when the diff touches permissions, personal data, admin, deletion or a new service route. The reviewer SHALL call each action as each real caller and write PASS or FAIL on the first line of `review-access.md`. A code change after a PASS SHALL cause a new review.

#### Scenario: Forbidden action works
- **WHEN** a caller without rights completes a forbidden action
- **THEN** the review is FAIL and the finding is blocking

#### Scenario: Slice without access rules
- **WHEN** a slice touches no permission, personal data, admin, deletion or service route
- **THEN** the flow skips the access review

#### Scenario: Permissions bug on the Fast route
- **WHEN** a Fast ticket changes a permission check
- **THEN** the access review runs
