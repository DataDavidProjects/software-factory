# factory-pipeline Specification

## Purpose
Define the pipeline stages, human gates and the build engine that runs them.

## Requirements

### Requirement: Stage artifacts live on disk
The system SHALL write each stage's output into its own folder under `.factory/<change-id>/` and SHALL derive run status from the files present.

#### Scenario: Status from files
- **WHEN** a user asks for the status of a change
- **THEN** the system reports each stage as missing, running, passed or failed using only the files on disk

#### Scenario: Interrupted run resumes
- **WHEN** a run is interrupted and started again for the same change
- **THEN** the system continues from the first stage that has no passing check and does not repeat passed stages

### Requirement: Stage check gates progress
The system SHALL require each stage to write a `check.md` whose first line is `pass` or `fail: <reason>`, and SHALL stop the run when a check fails.

#### Scenario: Failing check stops the run
- **WHEN** a stage writes a check starting with `fail`
- **THEN** no later stage starts and the status output shows the reason

#### Scenario: Missing check is a failure
- **WHEN** a stage finishes without writing a check
- **THEN** the system treats the stage as failed

### Requirement: Plan stage produces an OpenSpec change
The system SHALL have the plan stage produce a design-thinking brief and an OpenSpec change that passes strict validation before the plan check can pass.

#### Scenario: Valid plan
- **WHEN** the plan stage ends with a brief and a change that validates strictly
- **THEN** the plan check passes

#### Scenario: Invalid plan
- **WHEN** strict validation of the change fails
- **THEN** the plan check fails with the validator's message

### Requirement: Human gate after the plan
The system SHALL pause after a passing plan stage until a person approves the plan.

#### Scenario: Awaiting approval
- **WHEN** the plan check passes
- **THEN** the run status is waiting for approval and no tickets worker starts

#### Scenario: Plan rejected
- **WHEN** a person rejects the plan with notes
- **THEN** the notes are stored with the plan and the plan stage can be rerun

### Requirement: Stage contract limits context
The system SHALL give each stage a `CONTEXT.md` that names its exact input paths, its one job, what not to load, its outputs and its check, and SHALL start a stage's worker with only that contract, its references and its inputs.

#### Scenario: Worker context is bounded
- **WHEN** a build worker starts for a ticket
- **THEN** its loaded context is the stage contract, the stage references, the ticket, its spec slice and its tests, and no other ticket, stage output or previous run

#### Scenario: Contract input path no longer exists
- **WHEN** an input path in a stage contract does not resolve
- **THEN** the link check fails and the stage does not start

#### Scenario: Entry file stays small
- **WHEN** `factory init` writes the project's `AGENTS.md` pointer
- **THEN** the entry file only routes to the stage contracts and holds no stage rules

### Requirement: Ordered pipeline
The system SHALL run a change through the ordered stages listed in the project's pipeline configuration, and no stage SHALL choose or skip another stage.

#### Scenario: Stages run in order
- **WHEN** a run starts for a change
- **THEN** each stage starts only after the previous stage's check passed

#### Scenario: A stage cannot be skipped
- **WHEN** a user asks to start a stage whose previous stage has no passing check
- **THEN** the system refuses and names the missing stage

### Requirement: Default pipeline of the walking skeleton
The system SHALL ship a default pipeline of plan, tickets, build and gate, with a human gate after the plan and a merge approval after the gate.

#### Scenario: Skeleton runs end to end
- **WHEN** a person approves the plan and a ticket passes the gate
- **THEN** the ticket shows as ready to merge and waits for approval
