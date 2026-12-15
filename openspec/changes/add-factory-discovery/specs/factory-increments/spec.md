## ADDED Requirements

### Requirement: Rolling-wave planning
The system SHALL keep a roadmap of one-sentence increments and SHALL plan only the next increment in detail.

#### Scenario: Later increments stay sketches
- **WHEN** a roadmap has four increments
- **THEN** only the first unfinished increment has an OpenSpec change and tickets

#### Scenario: Plan uses what was learned
- **WHEN** an increment demo ends
- **THEN** the next increment's plan receives the demo notes and the open issues as inputs

### Requirement: Walking skeleton first
The system SHALL treat the first increment of a new project as the thinnest end-to-end slice that runs.

#### Scenario: Skeleton increment
- **WHEN** a project has no increments yet
- **THEN** the first increment's acceptance criteria require the whole path to run once, with minimal behaviour

### Requirement: Increment demo gate
The system SHALL run all scenarios of an increment against the running result when its tickets are merged and SHALL show a person the stored output before planning the next increment.

#### Scenario: Demo before next plan
- **WHEN** an increment's tickets are all merged
- **THEN** the system runs its scenarios, stores the output, and waits for a person before starting the next plan stage

### Requirement: Work in progress is limited
The system SHALL allow one increment in flight and SHALL cap parallel tickets at the configured limit.

#### Scenario: Second increment blocked
- **WHEN** an increment is unfinished
- **THEN** a plan for another increment does not start
