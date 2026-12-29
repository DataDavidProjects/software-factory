## ADDED Requirements

### Requirement: The syncer changes only the plan
The syncer role SHALL update tickets, tasks and specs to match the code. It SHALL NOT change code or tests, and SHALL NOT set a ticket to `built` or `done`. When the code breaks a safety, privacy, legal or payment rule, it SHALL keep the rule and report a question.

#### Scenario: Syncer edits code
- **WHEN** the syncer edits a source file
- **THEN** the guard blocks the call

#### Scenario: Code breaks a privacy rule
- **WHEN** the spec forbids cookies and the code sets one
- **THEN** the spec keeps the rule and the report has a question
