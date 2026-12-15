## ADDED Requirements

### Requirement: Value hypothesis in the brief
The system SHALL require the brief to state a value hypothesis: who benefits, what changes for them, the observable signal that would show the change, the baseline today and the condition under which the work is dropped.

#### Scenario: Missing signal
- **WHEN** the brief has no observable signal for the value
- **THEN** the interview asks for one and the plan stage does not start without it

### Requirement: Baseline before building
The system SHALL record a baseline for the observable signal during the plan stage, with evidence, and SHALL record when no baseline can be measured.

#### Scenario: Baseline measured
- **WHEN** the signal is a duration or a count that can be measured today
- **THEN** the plan stage stores the measured value and how it was measured

#### Scenario: No baseline possible
- **WHEN** the signal cannot be measured before the change
- **THEN** the plan states that, and the value check later rates the result at best `unproven`

### Requirement: Works is not valuable
The system SHALL treat "the change works" and "the change is worth keeping" as separate questions, and SHALL answer the second in its own stage after the increment demo.

#### Scenario: Passing gate, no value shown
- **WHEN** every ticket passed the gate and review but the signal did not move
- **THEN** the increment is rated `unproven` or `no-value`, not `valuable`

### Requirement: Claims ledger
The system SHALL list every claim of value in the demo notes and the pull request text and tag each as evidenced, observed or asserted, and SHALL show asserted claims as unproven in the report.

#### Scenario: Agent claims an improvement
- **WHEN** a result says a page is faster and no measurement against the baseline is stored
- **THEN** the claim is tagged asserted and listed as unproven

### Requirement: Reachability and no-op checks
The system SHALL check that new code is reachable from a real entry point, that scenario output differs from the baseline in the intended way, and that nothing is disabled behind an off switch, and SHALL report any failure as a value finding.

#### Scenario: Dead feature
- **WHEN** new code is not reached by any scenario or entry point
- **THEN** the value check lists it as unreachable

### Requirement: Skeptic pass
The system SHALL run a fresh session, with no builder notes, whose task is to falsify the value claims, covering whether the work is used, whether it changes behaviour against the baseline, whether less would give the same result and whether it grew beyond the brief.

#### Scenario: Smaller solution exists
- **WHEN** the skeptic shows that a smaller change would meet the success criteria
- **THEN** the finding is listed with the evidence and shown to the person at the value gate

### Requirement: Human value gate
The system SHALL ask the person to try the real result against the brief's success criteria and to choose keep, rework or drop, with drop as the recommended default when no value evidence exists.

#### Scenario: No evidence
- **WHEN** the value report has no evidenced claim
- **THEN** the recommended choice is drop and the person can override it

### Requirement: Value outcome after merge
The system SHALL check the observable signal again after a configured period, record whether the value held, and feed the result to the feedback loop.

#### Scenario: Value did not hold
- **WHEN** the signal at the later check matches the baseline
- **THEN** the increment is recorded as shipped without value and the retrospective counts it

### Requirement: Shipped-without-value rate is reported
The system SHALL report the share of merged increments rated `unproven` or `no-value` in each run report.

#### Scenario: Rate in report
- **WHEN** a run report is produced
- **THEN** it includes that share and the increments behind it
