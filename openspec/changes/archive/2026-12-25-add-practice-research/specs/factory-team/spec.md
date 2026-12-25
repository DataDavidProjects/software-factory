## ADDED Requirements

### Requirement: Best practices come from official sources
The planner SHALL search the official documentation when a slice uses a library, an API or a pattern that is new to the project. It SHALL write each rule with a link and a version in the brief. The refactorer SHALL check the code against these rules. No other role SHALL have a web search tool.

#### Scenario: New library
- **WHEN** a slice uses a library that the project does not use yet
- **THEN** the brief lists the rules with links and the user sees them at the brief gate

#### Scenario: Known stack
- **WHEN** the project already uses each library and pattern of the slice
- **THEN** the planner makes no search and the part `Practices` is `None`

#### Scenario: Broken rule
- **WHEN** the code breaks a rule of the brief
- **THEN** the refactorer fixes it without a behavior change or reports it
