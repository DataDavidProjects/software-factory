## MODIFIED Requirements

### Requirement: The planner sizes the work into a route
The `/factory:plan` skill SHALL give each input one route: Live for a small, visible change that is easy to undo, Fast for a bug, chore or refactor, Standard for one clear feature, Full for unclear work or work with many parts. It SHALL pick the lightest safe route. It SHALL state the route and the reason before it does more work.

#### Scenario: Small visible change
- **WHEN** the input is feedback on the copy, style or layout of a page
- **THEN** the skill picks the Live route and writes no ticket

#### Scenario: Small bug
- **WHEN** the input is a bug with a known cause
- **THEN** the skill picks the Fast route and writes one ticket

#### Scenario: Unclear idea
- **WHEN** the input has no clear done state
- **THEN** the skill picks the Full route and starts with a brief

## ADDED Requirements

### Requirement: Live work has no ceremony and a clear limit
The `/factory:live` skill SHALL make the change directly, with no ticket, no roles and no gate. It SHALL stop and propose a ticket before a change to login, permissions, personal data, payment, deletion, a schema or a service route.

#### Scenario: Page feedback
- **WHEN** the user asks to reduce a space on a page
- **THEN** the lead changes it, checks it and commits it with no role run

#### Scenario: Payment change
- **WHEN** the user asks for a change to the payment in a live session
- **THEN** the lead stops and proposes a ticket

### Requirement: A router picks the route without a command
The system SHALL give the routing rules to each session of a project that has a `.factory/` folder, and to no other project. The lead SHALL check risk before size, SHALL say the route and the reason in one line, and SHALL follow a route that the user names.

#### Scenario: Style request with no command
- **WHEN** the user types "less space above the title"
- **THEN** the lead says the Live route and makes the change

#### Scenario: Small but risky request
- **WHEN** the user types a one-line change to the login
- **THEN** the lead picks a ticket and not Live

#### Scenario: Other project
- **WHEN** a session starts in a project with no `.factory/` folder
- **THEN** the session gets no routing rules

### Requirement: The factory finds and repairs drift
The system SHALL list the code commits and the uncommitted files since the last sync point. It SHALL NOT count changes to `.factory/` or `openspec/`. The plan and slice skills SHALL run the sync before deep work when drift exists. The user SHALL approve the result before the sync point moves.

#### Scenario: Commits outside the factory
- **WHEN** a commit changes code after the sync point
- **THEN** `factory drift` lists the commit and its files

#### Scenario: Risky file
- **WHEN** a commit after the sync point changes a file with a risky name
- **THEN** `factory drift` lists the file as risky

#### Scenario: Rewritten history
- **WHEN** the marked commit is not in the history
- **THEN** the first ticket commit is the sync point

#### Scenario: Result rejected
- **WHEN** the user rejects the result of the sync
- **THEN** the sync point does not move
