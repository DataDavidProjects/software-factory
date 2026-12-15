## ADDED Requirements

### Requirement: Run becomes an Orca task graph
The system SHALL create one Orca run for a change and one task per stage or ticket, with dependencies taken from the ticket contract.

#### Scenario: Build tasks follow ticket dependencies
- **WHEN** ticket B depends on ticket A
- **THEN** B's build task is created with A's task as a dependency

#### Scenario: Independent tickets run together
- **WHEN** tickets have no dependency between them
- **THEN** their build tasks may run at the same time up to the configured parallel limit

### Requirement: Model and effort per stage
The system SHALL start each worker with the agent, model alias and effort configured for its stage, resolved to a provider model id by the agent adapter.

#### Scenario: Configured model used
- **WHEN** the build stage is configured with model `haiku` and effort `low`
- **THEN** each build worker is started with the resolved Haiku model id and low effort

#### Scenario: Unknown alias
- **WHEN** a stage names a model alias the agent adapter cannot resolve
- **THEN** the run does not start and the error names the stage and alias

### Requirement: One worktree per ticket
The system SHALL run each build worker in its own child worktree and SHALL never start two workers in the same worktree.

#### Scenario: Worktree isolation
- **WHEN** three build workers run at once
- **THEN** each has a separate worktree and a separate branch

### Requirement: Limits are configured and enforced
The system SHALL read every limit (parallel workers, retries per ticket, turns per worker, minutes per ticket and per run, and an optional budget estimate) from configuration, SHALL hold no limit as a literal in code, and SHALL enforce each one.

#### Scenario: Parallel limit
- **WHEN** ten tickets are ready and the limit is three
- **THEN** at most three workers run and the rest start as workers finish

#### Scenario: Limit reached pauses the run
- **WHEN** a run reaches a configured limit and `on_limit` is `pause`
- **THEN** the run enters a paused state, records which limit was reached and the progress so far, and starts no new worker until a person resumes, raises the limit or stops it

#### Scenario: Limit overridden per stage
- **WHEN** a stage sets its own limit in `factory.yaml`
- **THEN** that stage uses it and all other stages keep the default

#### Scenario: Retry cap
- **WHEN** a ticket fails its gate more times than the retry cap
- **THEN** the system stops retrying and escalates the ticket to a person

### Requirement: Failures are reported, not hidden
The system SHALL record a failed or lost worker as such and SHALL NOT mark its task as passed.

#### Scenario: Worker stops without a result
- **WHEN** Orca reports that a worker stopped without finishing
- **THEN** the stage check fails with the stop reason and the ticket is not retried automatically unless liveness is confirmed as exited

### Requirement: Merge needs a person
The system SHALL NOT merge, push or deploy, and SHALL pause for human approval before any ticket branch is merged.

#### Scenario: Approved ticket waits for merge approval
- **WHEN** the reviewer approves a ticket
- **THEN** the ticket shows as ready to merge and nothing is merged until a person approves
