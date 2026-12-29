# factory-team Specification

## Purpose
Run a change as a small team of roles, each limited by a hook, with a person at the gates.

## Requirements

### Requirement: Roles are limited by a table
The system SHALL read each role's write, read and shell limits from `roles.json`, and SHALL merge a project override from `.factory/roles.json`. It SHALL refuse a table with an unknown field or an unknown pattern name.

#### Scenario: Unknown pattern
- **WHEN** a role names a pattern that the table does not define
- **THEN** loading fails and names the pattern

### Requirement: One guard hook blocks a call that breaks a limit
The system SHALL run a `PreToolUse` hook for file tools and the shell. It SHALL exit with code 2 and a reason when the calling subagent breaks a limit of its role. It SHALL NOT block the main session, an agent that is not in the table, or a call it cannot read.

#### Scenario: Builder edits a test
- **WHEN** the builder subagent edits a file that matches the tests pattern
- **THEN** the call is blocked and the reason is returned to the subagent

#### Scenario: Main session
- **WHEN** the main session edits any file
- **THEN** the hook allows the call

### Requirement: Information barriers
The system SHALL stop the tester from reading `design.md` and a reviewer from reading any verdict file, through file tools and through the shell.

#### Scenario: Reviewer reads a verdict
- **WHEN** a reviewer runs a command that names a path under `verdicts/`
- **THEN** the command is blocked

### Requirement: Events are logged
The system SHALL append a role start, a role stop and each block to `.factory/events.jsonl`. A failed write SHALL NOT change a decision.

#### Scenario: Block logged
- **WHEN** the guard blocks a call
- **THEN** one `wall_block` event holds the role, the tool and the reason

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

### Requirement: Retro proposals carry evidence
The retro role SHALL write only `findings.json` and `retro.md`, and the proposer SHALL write only `proposals.json`, in `.factory/retros/<id>/`. Each proposal SHALL link to a finding that lists its evidence.

#### Scenario: Retro writes another file
- **WHEN** the retro role writes a path other than its two outputs
- **THEN** the guard blocks the write

### Requirement: Retro, proposer and improver are separate roles
The retro role SHALL write only facts with evidence. The proposer SHALL turn each finding into a proposal with a metric and a quality guard. The improver SHALL apply only proposals that a person approved, one commit each, and SHALL NOT edit hooks, the role table, tests or specs.

#### Scenario: Unapproved proposal
- **WHEN** a proposal has status proposed
- **THEN** the improver does not apply it

#### Scenario: Improver edits the role table
- **WHEN** the improver writes `roles.json`
- **THEN** the guard blocks the write

### Requirement: Real tokens are logged per role
The system SHALL log the processed tokens, output tokens, model and wall time of each subagent when it stops, counting each message once.

#### Scenario: Subagent stops
- **WHEN** a subagent stops
- **THEN** one `role_end` event holds its tokens and wall time

### Requirement: Shell checks work per command segment
The guard SHALL check each segment of a shell command, split on `;`, `&` and `|`, and SHALL ignore redirects to `/dev/null`. A project SHALL be able to deny command patterns for every role.

#### Scenario: Chained command
- **WHEN** the builder runs `ls tests && echo x > out.txt`
- **THEN** the guard allows it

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

### Requirement: Changes are checked when a role ends
The system SHALL compare the files with their state at the start of the role. It SHALL send the role back once with the list of changes outside its limits. It SHALL log an open breach if a change remains, and SHALL NOT revert a file itself.

#### Scenario: Write through a script
- **WHEN** the builder changes a test through a script and ends
- **THEN** the role gets the path and the reason and continues

#### Scenario: Breach stays
- **WHEN** the role ends again and the change is still there
- **THEN** the role stops and one `wall_breach_open` event is logged

#### Scenario: Role closes a ticket
- **WHEN** a role sets a ticket to `built` or `done`
- **THEN** the change is a breach

### Requirement: A broken role table blocks the roles
The system SHALL block each guarded call of a factory role when the role table does not load. It SHALL NOT block the main session.

#### Scenario: Syntax error in the override
- **WHEN** `.factory/roles.json` is not valid JSON and the builder edits a file
- **THEN** the call is blocked and the reason names the role table

### Requirement: A role gets its approved lessons
The system SHALL give a role the text of `.factory/lessons/<role>.md` each time the role starts. Only the improver SHALL write that folder.

#### Scenario: Lesson for the builder
- **WHEN** a lesson file for the builder exists and the builder starts
- **THEN** the builder gets the lesson and other roles do not

### Requirement: Best practices come from official sources
The planner SHALL search the official documentation when a slice uses a library, an API or a pattern that is new to the project. It SHALL write each rule with a link and a version in the brief. The refactorer SHALL check the code against these rules. No other role SHALL have a web search tool.

#### Scenario: New library
- **WHEN** a slice uses a library that the project does not use yet
- **THEN** the brief lists the rules with links and the user sees them at the brief gate

#### Scenario: Known stack
- **WHEN** the project already uses each library and pattern of the slice
- **THEN** the planner makes no search and the part `Practices` is `None`

#### Scenario: Broken rule
- **WHEN** the code breaks a rule of the brief
- **THEN** the refactorer fixes it without a behavior change or reports it

### Requirement: A guard that cannot run blocks the roles
The system SHALL find Python 3.10 or later on the PATH. When the guard cannot run, the system SHALL block each guarded call of a factory role and SHALL name the problem. It SHALL NOT block the main session.

#### Scenario: Old default Python
- **WHEN** `python3` is older than 3.10 and a newer version is on the PATH
- **THEN** the guard runs with the newer version

#### Scenario: No good Python
- **WHEN** no Python 3.10 or later is on the PATH and the builder edits a file
- **THEN** the call is blocked and the reason names the problem

### Requirement: A role gets the skills of the project
The system SHALL give a role the skill names that `.factory/config.json` maps to it, each time the role starts. The `/factory:plan` skill SHALL propose the map once per project and SHALL write it only after the user approves it.

#### Scenario: Skills for the builder
- **WHEN** the map lists skills for the builder and the builder starts
- **THEN** the builder gets these names and other roles do not

#### Scenario: Broken map
- **WHEN** the map does not load
- **THEN** the role starts with its lessons and a message that names the problem

#### Scenario: First plan
- **WHEN** the config has no `skills` key and the user runs `/factory:plan`
- **THEN** the skill proposes a map and waits for the user

### Requirement: The syncer changes only the plan
The syncer role SHALL update tickets, tasks and specs to match the code. It SHALL NOT change code or tests, and SHALL NOT set a ticket to `built` or `done`. When the code breaks a safety, privacy, legal or payment rule, it SHALL keep the rule and report a question.

#### Scenario: Syncer edits code
- **WHEN** the syncer edits a source file
- **THEN** the guard blocks the call

#### Scenario: Code breaks a privacy rule
- **WHEN** the spec forbids cookies and the code sets one
- **THEN** the spec keeps the rule and the report has a question
