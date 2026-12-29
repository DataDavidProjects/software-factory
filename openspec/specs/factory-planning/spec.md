# factory-planning Specification

## Purpose

Turn an idea, a bug or a chore into tickets of the right size, and keep the ticket as the single source of truth for each piece of work.

## Requirements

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

### Requirement: The Full route stops at the outline
On the Full route the planner SHALL write a brief, a PRD and an epic outline. The skill SHALL stop for the user to approve the outline. It SHALL write stories only for the next epic.

#### Scenario: Outline not approved
- **WHEN** the user has not approved the outline
- **THEN** no story file exists

#### Scenario: Later epics
- **WHEN** the user approves the outline
- **THEN** only the first epic has story files and later epics have an outline entry only

### Requirement: The ticket is the spec
Each ticket SHALL be a file under `.factory/tickets/` that holds the requirements, the out-of-scope list, the done criteria, a status, a route, a `hitl` flag and an `after` list. Each role SHALL work from the ticket or from the brief made from it.

#### Scenario: Story file
- **WHEN** the planner writes a story
- **THEN** the file has a status of `backlog` or `ready`, a route, a `hitl` flag and an `after` list

### Requirement: A build stops at built
The `/factory:slice` skill SHALL take a ticket id and SHALL set the status to `built` when the tests pass and the access review, if needed, is PASS. Only the user SHALL decide `done`.

#### Scenario: Slice ends
- **WHEN** the last role ends and the tests pass
- **THEN** the ticket status is `built` and the skill asks the user to set `done`

#### Scenario: Blocked ticket
- **WHEN** a ticket lists an `after` ticket that is not `done`
- **THEN** the skill does not start the ticket

### Requirement: The retro runs per epic or on a trigger
The factory SHALL run the retro when all stories of an epic are `done`, or when one run of a ticket has three FAIL rounds, two wall blocks or breaches, or one open breach, or when the user asks. The count SHALL restart after a retro. It SHALL NOT run the retro after every ticket.

#### Scenario: Normal ticket
- **WHEN** a ticket is `done` and its epic has open stories
- **THEN** no retro runs

#### Scenario: Repeated wall blocks
- **WHEN** a second wall block is logged for one ticket
- **THEN** the skill stops, runs the retro and asks the user

#### Scenario: Blocks of another ticket
- **WHEN** another ticket starts and gets two wall blocks
- **THEN** the first ticket has no trigger

### Requirement: A slice has a start and a close
The `/factory:slice` skill SHALL build each ticket on its own branch and SHALL refuse to start with uncommitted changes. After the user sets `done`, it SHALL archive a finished OpenSpec change and merge the branch into the base. It SHALL NOT push.

#### Scenario: Uncommitted changes
- **WHEN** the working tree has uncommitted changes at the start
- **THEN** the skill stops and asks the user

#### Scenario: Merge conflict
- **WHEN** the merge has a conflict
- **THEN** the skill aborts the merge and asks the user

### Requirement: A human step stops the slice
The skill SHALL show the human step of a ticket with `hitl: true` and SHALL NOT set the ticket to `done` before the user confirms the step.

#### Scenario: Step before the build
- **WHEN** the user says that the step must happen first
- **THEN** the build waits for the confirmation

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
