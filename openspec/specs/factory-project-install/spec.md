# factory-project-install Specification

## Purpose
Define how the factory installs into a project, layered config and stage roles.

## Requirements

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
The system SHALL provide a `factory doctor` command that verifies the OpenSpec, git and chosen agent CLIs, the subscription login and the absence of an API key, and reports each result.

#### Scenario: Missing CLI
- **WHEN** a configured agent's CLI is not installed
- **THEN** doctor reports it and the run command refuses to start

### Requirement: Plugin delivers stage skills
The system SHALL ship a Claude Code plugin whose skills each trigger one stage and call the bundled `factory` command for the deterministic work.

#### Scenario: Skill triggers stage
- **WHEN** a user invokes the plan skill
- **THEN** it runs the plan stage through `factory` and does not duplicate the stage rules in the skill text

### Requirement: Stage roles are profiles
The system SHALL define each stage's worker by a role profile of model, effort, skills and context, SHALL default the skills to the stage's delegated installed skill and the context to the stage's ICM contract, and SHALL let a project add skills and context files per stage in `factory.yaml`.

#### Scenario: Project adds a skill to one stage
- **WHEN** a project lists an extra installed skill under the build stage
- **THEN** only build workers receive it and every other stage is unchanged

#### Scenario: Unknown skill
- **WHEN** a profile names a skill that is not installed
- **THEN** loading the configuration fails and names the stage and the skill

#### Scenario: Worker gets only its own context
- **WHEN** a worker starts for a stage
- **THEN** it receives that stage's context files and none from other stages
