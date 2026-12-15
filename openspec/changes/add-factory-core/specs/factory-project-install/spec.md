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

### Requirement: Installable as a versioned plugin
The system SHALL install as a Claude Code plugin from a marketplace in a git repository, report its version, and carry no project-specific code, so an existing repository adopts it without changing its own source.

#### Scenario: Install and report version
- **WHEN** a user installs the plugin and runs `factory --version`
- **THEN** it prints a semantic version that matches the release tag and `plugin.json`

#### Scenario: Existing repository adopts it
- **WHEN** a user runs `factory init` in an existing repository
- **THEN** only `factory.yaml`, `.factory/`, one pointer line in `AGENTS.md` and the marketplace entries in `.claude/settings.json` are added

### Requirement: Teammate registration
The system SHALL write the marketplace registration into the project's `.claude/settings.json` so that a teammate's session registers it after trusting the folder, and SHALL print the one remaining install command.

#### Scenario: Teammate opens the project
- **WHEN** a teammate trusts the folder and the plugin is not yet installed
- **THEN** the session reminds them of the single install command and nothing else is required

### Requirement: Projects pin a factory version
The system SHALL record the factory version or commit a project accepts in `factory.yaml` and SHALL refuse to run when the installed plugin is outside that range.

#### Scenario: Version outside range
- **WHEN** the installed plugin is older than the project's required minimum
- **THEN** the command stops and names the required and installed versions

### Requirement: Upgrades are deliberate and migrate project files
The system SHALL provide `factory upgrade` that shows what a new version changes, applies versioned migrations to `factory.yaml` and `.factory/` only after confirmation, and leaves a project untouched when a person declines. A session hook SHALL report a schema version older than the plugin's.

#### Scenario: Migration needed
- **WHEN** a new version changes the layout of `.factory/`
- **THEN** `factory upgrade` lists the migration, applies it on confirmation and records the new schema version

#### Scenario: No change needed
- **WHEN** the project already matches the installed version
- **THEN** `factory upgrade` reports that nothing is needed and changes nothing

### Requirement: Rollback by pin
The system SHALL support returning a project to an earlier release by moving its pin, and SHALL document the step.

#### Scenario: Roll back
- **WHEN** a project moves its pin to the previous tag
- **THEN** the earlier plugin version loads and `factory doctor` reports any schema difference

### Requirement: Plugin compatibility
The system SHALL declare the minimum Claude Code version in `engines`, and `factory doctor` SHALL report a mismatch between the plugin, its schema version and the installed Claude Code.

#### Scenario: Mismatch reported
- **WHEN** the installed Claude Code is older than `engines` requires
- **THEN** doctor names both versions and the fix

### Requirement: Releases are built and checked by a pipeline
The system SHALL build each release through a pipeline that runs plugin validation in strict mode, the type check, lint and tests, OpenSpec validation, the behavior evals above a threshold with a cost cap, the version-drift audit and the public-repository hygiene check, and produces a tagged release with a changelog entry.

#### Scenario: Release blocked by a failing check
- **WHEN** a test, validation, eval or hygiene check fails
- **THEN** no tag is produced

#### Scenario: Release produced
- **WHEN** all checks pass on a version bump
- **THEN** a tag `factory--vX.Y.Z` and a changelog entry are produced

### Requirement: Public repository hygiene
The system SHALL fail the release when any tracked file contains an absolute home path, an email address, a token pattern or a run record from a real project.

#### Scenario: Personal path committed
- **WHEN** a tracked file contains `/Users/<name>/`
- **THEN** the hygiene check fails and names the file and line

### Requirement: Done is enforced by hooks
The system SHALL ship plugin-level `TaskCompleted` and `SubagentStop` hooks that run `factory gate` and block completion with the reason when it fails.

#### Scenario: Worker claims done with a failing test
- **WHEN** a worker reports a ticket complete and the gate fails
- **THEN** the hook blocks completion and returns the failing command and output
