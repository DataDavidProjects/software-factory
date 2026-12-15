## ADDED Requirements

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
