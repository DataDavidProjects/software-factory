## ADDED Requirements

### Requirement: Doctor checks the knowledge root and the stacks
The system SHALL report in `factory doctor` whether the knowledge root resolves, whether each component's practice paths exist and how many pages each would index, per stack, and SHALL report a missing root as a failure only when a stack is enabled.

#### Scenario: Disabled stack with missing root
- **WHEN** a stack is declared with `enabled: false` and the root does not resolve
- **THEN** doctor reports a warning and exits without failure

#### Scenario: Enabled stack with missing root
- **WHEN** an enabled stack names practices and the root does not resolve
- **THEN** doctor reports a failure that names the stack and the path

### Requirement: Schema 3 adds stacks without changing old projects
The system SHALL migrate a schema 2 `factory.yaml` to schema 3 by adding optional `knowledge`, `components` and `stacks` keys, SHALL show the plan and ask before changing the file, and SHALL leave behavior unchanged for a project that declares neither.

#### Scenario: Upgrade from schema 2
- **WHEN** `factory upgrade` runs on a schema 2 project
- **THEN** it shows the plan once, asks, and on decline changes nothing
