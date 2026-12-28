## ADDED Requirements

### Requirement: A role gets the skills of the project
The system SHALL give a role the skill names that `.factory/config.json` maps to it, each time the role starts. The `/factory:plan` skill SHALL propose the map once per project and SHALL write it only after the user approves it.

#### Scenario: Skills for the builder
- **WHEN** the map lists skills for the builder and the builder starts
- **THEN** the builder gets these names and other roles do not

#### Scenario: Broken map
- **WHEN** the map does not load
- **THEN** the role starts with its lessons and a message that names the problem

#### Scenario: First plan
- **WHEN** the config has no `skills` key and the user runs `/factory:plan`
- **THEN** the skill proposes a map and waits for the user
