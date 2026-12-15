## ADDED Requirements

### Requirement: Human gate decisions are recorded as feedback
The system SHALL record every human decision at the plan gate, the merge gate and on escalated tickets, with the reason and the artifact it concerns.

#### Scenario: Reviewer verdict overturned
- **WHEN** a person merges a ticket the reviewer rejected, or refuses one the reviewer approved
- **THEN** the record notes the disagreement with both verdicts and the person's reason

### Requirement: Retrospective reads records only
The system SHALL build the retrospective input from the run record and gate decisions and SHALL NOT give the critic the stage prompts, skills or factory code.

#### Scenario: Critic input
- **WHEN** a retrospective starts
- **THEN** its input holds the rubric, traces and programmatic scores and none of the factory's own prompts

### Requirement: Failure patterns are counted before proposals
The system SHALL group failures by stage and symptom with a count, and SHALL write a proposal only for patterns above a configured threshold.

#### Scenario: Pattern below threshold
- **WHEN** a failure appears once
- **THEN** no proposal is written and the count is kept for later runs

#### Scenario: Pattern above threshold
- **WHEN** the same symptom appears at the configured count in one stage
- **THEN** a proposal names the stage, the pattern, the evidence and the proposed change

### Requirement: Proposals are decided by a person and never repeated
The system SHALL register each proposal under a stable key with a status of open, accepted, rejected, deferred or done, SHALL apply nothing without acceptance, and SHALL NOT raise a rejected or deferred proposal again.

#### Scenario: Rejected proposal
- **WHEN** a person rejects a proposal and the same pattern recurs
- **THEN** the system does not propose it again and the retrospective notes that the key is settled

### Requirement: Factory changes are versioned and regression gated
The system SHALL apply each accepted change as one release candidate on a single version line and SHALL promote it only if the regression set shows no pass-to-fail case.

#### Scenario: Regression blocks promotion
- **WHEN** a release candidate turns a previously passing regression case into a failure
- **THEN** the candidate is not promoted, even if the average score rose

#### Scenario: Fix without regression
- **WHEN** a candidate turns failing cases into passes with no pass-to-fail case
- **THEN** it becomes promotable and a person confirms the promotion

### Requirement: The factory never changes its own safeguards
The system SHALL NOT let any proposal or automated step modify gate commands, tests, lint or type settings, hold categories, permission limits or the configuration file, and SHALL route such changes to a person.

#### Scenario: Proposal touches the gate
- **WHEN** a proposal would change a gate command
- **THEN** it is marked manual-only and is not applied by the system

### Requirement: Lessons feed the next attempt
The system SHALL store an approved lesson in the reference file of the stage it concerns, so the next attempt for that stage loads it through the stage contract.

#### Scenario: Approved lesson
- **WHEN** a person approves a lesson for the build stage
- **THEN** the lesson appears in the build stage references and in no other stage

### Requirement: Shipped skills have evals
The system SHALL keep a small eval for each stage skill it ships and SHALL report a skill that the model passes without loading it as a retirement candidate.

#### Scenario: Skill no longer needed
- **WHEN** a stage skill's eval passes with the skill removed
- **THEN** the retrospective lists the skill as a candidate for retirement
