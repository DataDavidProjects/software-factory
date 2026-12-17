## ADDED Requirements

### Requirement: Stack and generic agents are compared from run records
The system SHALL group tickets by stack and by the agent that built them using the dispatch records, SHALL report first-pass rate, retries, escalations and tokens per ticket for each arm with the ticket count next to every rate, and SHALL make no model call to produce the comparison.

#### Scenario: Comparison from stored runs
- **WHEN** `factory eval from-runs --by stack` runs over stored changes
- **THEN** it prints both arms for each stack from the records and makes no `claude` call

#### Scenario: Not enough data
- **WHEN** an arm has fewer tickets than the configured minimum
- **THEN** the report says there is not enough data and does not apply the enable rule

### Requirement: The enable rule is explicit and needs the owner
The system SHALL state the enable rule in the report (minimum tickets per arm, no lower first-pass rate, no higher retries plus escalations, a token ratio limit), SHALL show whether each condition holds, and SHALL NOT change `enabled` itself.

#### Scenario: Stack meets the rule
- **WHEN** every condition holds with enough tickets
- **THEN** the report says the stack meets the rule and that the owner decides whether to set `enabled: true`

#### Scenario: Stack does not meet the rule
- **WHEN** the stack agent has a lower first-pass rate than the generic agent
- **THEN** the report says the stack does not meet the rule and `enabled` stays false

### Requirement: Practice use is reported
The system SHALL collect the practice pages that workers reported as used and as unclear, SHALL list them per stack with counts, and SHALL record the practice manifest hash with each ticket so a result can be tied to the exact pages.

#### Scenario: Unclear page
- **WHEN** three workers report the same page as unclear
- **THEN** the report lists the page with a count of three for the owner to improve in the knowledge root

### Requirement: A judged practice score is advisory
The system SHALL treat any judged "followed the practice" score as advisory, SHALL show it apart from the run-record metrics, and SHALL NOT use it to enable or disable a stack.

#### Scenario: Judged score present
- **WHEN** a judged practice score is available
- **THEN** it is shown as advisory and the enable rule ignores it
