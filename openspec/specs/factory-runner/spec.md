# factory-runner Specification

## Purpose
Define the runner port and the headless Claude worker baseline adapter.

## Requirements

### Requirement: Subscription only
The system SHALL start workers only through Claude Code sessions that use the owner's Claude subscription login, and SHALL refuse to start a run when an API key is present in the worker environment or when the runner cannot show the claude.ai subscription login.

#### Scenario: API key in environment
- **WHEN** `ANTHROPIC_API_KEY` is set in the environment a worker would inherit
- **THEN** the run does not start and the error names the variable

### Requirement: Run becomes a task graph on a runner port
The system SHALL create one run for a change and one task per stage or ticket through a runner port, with dependencies taken from the ticket contract. The adapter in this change SHALL start each worker as a headless `claude -p` session in its own worktree, which needs nothing beyond the `claude` CLI, and the port SHALL let further adapters be added later without changing any stage. The system SHALL provide the task graph, decision gates and worktree handling itself, and SHALL ship one contract test suite (dependencies, one worktree per ticket, limits, gates, stop, retry, release) that every adapter must pass.

#### Scenario: Build tasks follow ticket dependencies
- **WHEN** ticket B depends on ticket A
- **THEN** B's build task is created with A's task as a dependency

#### Scenario: Decision gate on the baseline
- **WHEN** a decision gate is open on a ticket
- **THEN** the factory holds it in the run record and starts no dependent worker until a person resolves it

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

### Requirement: Model policy by role
The system SHALL assign Opus to thinking stages (plan, confidence, review, value skeptic), Sonnet to structuring stages (tickets, tests, retro) and Haiku or Sonnet to build, and SHALL escalate a build ticket one tier (Haiku to Sonnet, Sonnet to Opus) after a gate failure instead of retrying at the same tier.

#### Scenario: Thinking stage on Opus
- **WHEN** the plan stage starts with default configuration
- **THEN** its worker is started with the Opus alias

#### Scenario: Build escalates after a failed gate
- **WHEN** a Haiku build worker's ticket fails its gate
- **THEN** the retry runs on Sonnet and the run record notes the escalation

#### Scenario: Escalation is bounded
- **WHEN** a ticket has failed at the top configured tier and used its retries
- **THEN** it is escalated to a person

### Requirement: One worktree per ticket
The system SHALL run each build worker in its own child worktree and SHALL never start two workers in the same worktree.

#### Scenario: Worktree isolation
- **WHEN** three build workers run at once
- **THEN** each has a separate worktree and a separate branch

### Requirement: A dependent ticket starts from its dependency's work
The system SHALL create a dependent ticket's worktree from the branch of the ticket it depends on, and SHALL NOT start it from the base ref when the dependency produced changes.

#### Scenario: Dependent sees upstream files
- **WHEN** ticket B depends on ticket A and A created `a.txt`
- **THEN** B's worktree is created from A's branch and contains `a.txt`

#### Scenario: Several dependencies
- **WHEN** a ticket depends on two tickets whose branches both changed files
- **THEN** the system does not start it and escalates to a person, because no single branch holds both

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
- **WHEN** the runner reports that a worker stopped without finishing
- **THEN** the stage check fails with the stop reason and the ticket is not retried automatically unless liveness is confirmed as exited

#### Scenario: Stopped is not failed
- **WHEN** the runner reports a stopped or abandoned worker and its task as blocked
- **THEN** the system records a lost worker with the stop reason, not a failed gate, and does not count it as a pass

#### Scenario: Retry reuses the ticket's worktree
- **WHEN** a failed or stopped ticket is retried
- **THEN** the retry is started against the same task with the previous dispatch as its origin, and the run record links the two dispatches

### Requirement: Stuck workers are stopped, never abandoned
The system SHALL end a stuck, stalled or cancelled worker with the runner's stop command and SHALL NOT use a command that leaves the worker process running. After stopping, it SHALL confirm that the worker's liveness is `exited` before recording it as lost.

#### Scenario: Stall ends with a stop
- **WHEN** a worker has had no new event for the stall limit
- **THEN** the system stops it, confirms liveness is `exited`, and records it as lost, never as passed

#### Scenario: Process still live after stop
- **WHEN** a worker's liveness is still `live` after the stop command
- **THEN** the run pauses, records the worker as possibly running, and asks a person to end it

#### Scenario: Abandon is unavailable
- **WHEN** any code path would end a worker
- **THEN** it uses the stop command, and the adapter exposes no abandon operation

### Requirement: Stop is confirmed by liveness, not by the reply
The system SHALL treat a stop as complete only when the worker's process is observed as exited, polling for up to a configured number of seconds after the stop reply.

#### Scenario: Process lingers after the stop reply
- **WHEN** a stop returns success but the worker's process is still running
- **THEN** the system keeps polling until it exits or the configured wait ends, and on timeout pauses the run and asks a person

### Requirement: Settled workers are released
The system SHALL release each worker's terminal after the worker settles as passed, failed or stopped, so no settled worker stays live.

#### Scenario: Failed worker released
- **WHEN** a worker reports failure and its result is recorded
- **THEN** the system releases it and no worker from that ticket stays live

#### Scenario: Live count never exceeds the parallel limit
- **WHEN** workers have settled but not been released
- **THEN** they are not counted as running workers for the parallel limit, and the run still releases them before the run ends

### Requirement: Worker worktrees are ignored and removed
The system SHALL keep the runner's worktree directories out of version control and SHALL remove each ticket's worktree once the ticket is merged or dropped.

#### Scenario: Init ignores worktree paths
- **WHEN** `factory init` runs in a repository
- **THEN** `.claude/worktrees/` and the factory's own worktree directory are listed in `.gitignore`

#### Scenario: Settled worktree removed
- **WHEN** a ticket is merged or dropped
- **THEN** its worktree and branch are removed and the run record notes it

### Requirement: Merge needs a person
The system SHALL NOT merge, push or deploy, and SHALL pause for human approval before any ticket branch is merged.

#### Scenario: Approved ticket waits for merge approval
- **WHEN** the reviewer approves a ticket
- **THEN** the ticket shows as ready to merge and nothing is merged until a person approves
