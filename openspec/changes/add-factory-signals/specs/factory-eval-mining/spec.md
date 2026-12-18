## Purpose

Turn recorded sessions into eval cases that a person can approve. The factory proposes. A person decides.

## ADDED Requirements

### Requirement: Signals come from observable facts
The system SHALL detect a signal only from observable facts: a failed gate, a retry, an escalation, a rejected merge, a user edit to a worker file before the merge, a denied permission and a reverted commit. It SHALL NOT infer a signal with a model.

#### Scenario: User edit before the merge
- **WHEN** the user changes a file a worker wrote, before the merge
- **THEN** the miner records a user-edit signal for that ticket

#### Scenario: Clean run
- **WHEN** a ticket has no failure fact
- **THEN** the miner proposes no case from it

### Requirement: The miner proposes cases, a person approves
The system SHALL write each mined case with `status: proposed` under `.factory/feedback/proposed/`. It SHALL move a case to `evals/cases/` only after `factory signals approve <id>`.

#### Scenario: Approve
- **WHEN** the user runs `factory signals approve` for a proposed case
- **THEN** the case file is valid for `factory eval run` and shows its source ticket and signal

#### Scenario: No approval
- **WHEN** a proposed case has no approval
- **THEN** no eval run reads it

### Requirement: A case uses deterministic checks first
The system SHALL give each case the input, the signal that produced it and the deterministic checks that apply (gate, scope, schema, token budget). It SHALL NOT add a judged check unless the person adds it at approval.

#### Scenario: Failed gate
- **WHEN** a ticket failed its gate in a session
- **THEN** the proposed case holds the ticket, the failing command and the gate check

### Requirement: Duplicates and noise are limited
The system SHALL skip a case whose input and signal match an existing case, and SHALL propose at most a configured number of cases per run.

#### Scenario: Same failure twice
- **WHEN** two tickets fail the same way on the same input
- **THEN** the miner proposes one case and records both tickets as sources

### Requirement: Rates show their counts
The system SHALL show the count next to every rate it reports, and SHALL refuse to claim a change when the count is below the configured minimum.

#### Scenario: Small sample
- **WHEN** a signal type has 4 tickets and the minimum is 20
- **THEN** the report shows "4 tickets, not enough data" and no trend
