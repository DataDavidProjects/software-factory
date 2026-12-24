# Spec Delta

## MODIFIED Requirements

### Requirement: The flow has two human gates
The `/factory:slice` skill SHALL stop for the user after the brief and after the refactor, and SHALL leave the ticket at `built` until the user sets `done`. The retro SHALL NOT follow each slice: the retro SHALL run per epic or on a trigger, and the skill SHALL apply no proposal without the user's decision.

#### Scenario: Retro proposals
- **WHEN** the retro role ends
- **THEN** the skill shows `proposals.json` and changes nothing

#### Scenario: Ticket not done
- **WHEN** the refactor ends and the user has not set `done`
- **THEN** the retro does not run
