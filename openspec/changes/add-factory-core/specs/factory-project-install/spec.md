## ADDED Requirements

### Requirement: Project-agnostic installation
The system SHALL install once on a machine and be usable in any git repository without project-specific code.

#### Scenario: Init in a new repository
- **WHEN** a user runs `factory init` in a repository
- **THEN** `factory.yaml` and `.factory/` are created, one pointer line is added to `AGENTS.md`, and no other project file changes

#### Scenario: Init is idempotent
- **WHEN** `factory init` runs again
- **THEN** existing files are unchanged and the command reports that nothing was needed

### Requirement: Layered configuration
The system SHALL load shipped defaults and apply project overrides stage by stage, and SHALL reject unknown keys.

#### Scenario: Partial override
- **WHEN** a project overrides only the build model
- **THEN** all other stages keep their defaults

#### Scenario: Unknown key
- **WHEN** `factory.yaml` contains a key the schema does not define
- **THEN** loading fails and names the key

### Requirement: Agent port with Claude in version 1
The system SHALL start every worker through one agent port, SHALL ship only a Claude adapter in version 1, and SHALL let an adapter own its model alias table.

#### Scenario: Claude models per stage
- **WHEN** a stage names the model alias `sonnet`
- **THEN** the Claude adapter resolves it to the installed model id

#### Scenario: Unsupported agent
- **WHEN** a stage names an agent that has no adapter
- **THEN** loading the configuration fails and names the stage

### Requirement: Environment check
The system SHALL provide a `factory doctor` command that verifies the Orca, OpenSpec, git and chosen agent CLIs and reports each result.

#### Scenario: Missing CLI
- **WHEN** a configured agent's CLI is not installed
- **THEN** doctor reports it and the run command refuses to start

### Requirement: Plugin delivers stage skills
The system SHALL ship a Claude Code plugin whose skills each trigger one stage and call the bundled `factory` command for the deterministic work.

#### Scenario: Skill triggers stage
- **WHEN** a user invokes the plan skill
- **THEN** it runs the plan stage through `factory` and does not duplicate the stage rules in the skill text
