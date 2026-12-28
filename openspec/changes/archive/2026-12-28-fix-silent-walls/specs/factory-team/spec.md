## ADDED Requirements

### Requirement: A guard that cannot run blocks the roles
The system SHALL find Python 3.10 or later on the PATH. When the guard cannot run, the system SHALL block each guarded call of a factory role and SHALL name the problem. It SHALL NOT block the main session.

#### Scenario: Old default Python
- **WHEN** `python3` is older than 3.10 and a newer version is on the PATH
- **THEN** the guard runs with the newer version

#### Scenario: No good Python
- **WHEN** no Python 3.10 or later is on the PATH and the builder edits a file
- **THEN** the call is blocked and the reason names the problem
