## ADDED Requirements

### Requirement: Triage decides whether a task needs the factory
The system SHALL provide a triage command that returns exactly one of `use-factory`, `do-directly` or `needs-clarification` for a task description, with the rule that decided it.

#### Scenario: Larger change goes to the factory
- **WHEN** a task changes behaviour visible to users and has three or more acceptance criteria
- **THEN** triage returns `use-factory` and names the matching rule

#### Scenario: Simple task bypasses the factory
- **WHEN** a task matches no rule that requires the factory
- **THEN** triage returns `do-directly` and writes nothing into `.factory/`

#### Scenario: Unclear task
- **WHEN** a task has no stated outcome or acceptance criteria
- **THEN** triage returns `needs-clarification` and lists the missing information

### Requirement: Sensitive areas always use the factory
The system SHALL return `use-factory` for any task that touches a configured hold category, regardless of size.

#### Scenario: Migration task
- **WHEN** a task touches a database migration and `migrations` is a hold category
- **THEN** triage returns `use-factory` with human approval required before merge

### Requirement: Triage is overridable
The system SHALL let a person override a triage result in either direction and SHALL record the override.

#### Scenario: Person forces the factory
- **WHEN** a person overrides `do-directly` with `use-factory`
- **THEN** the run starts and the record notes the override and who made it
