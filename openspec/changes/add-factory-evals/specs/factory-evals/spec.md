## ADDED Requirements

### Requirement: Evals run on the subscription only
The system SHALL run every judge and every subject call through the `claude` CLI under the claude.ai login, and SHALL refuse to start an eval run when `ANTHROPIC_API_KEY` or any variable in `forbid_env` is set.

#### Scenario: API key present
- **WHEN** `factory eval` starts with `ANTHROPIC_API_KEY` set
- **THEN** it exits before any call, names the variable and writes no report

#### Scenario: Library default judge
- **WHEN** an evaluator is built without an explicit judge
- **THEN** construction fails, so no library default provider is ever called

### Requirement: Cases are versioned data
The system SHALL load eval cases from versioned dataset files that name the stage, the input, the expected checks and a seeded defect where one is planted, and SHALL fail loading on an unknown stage or a missing field.

#### Scenario: Seeded defect case
- **WHEN** a review case plants a known bug
- **THEN** the case lists the defect and the review passes only if its findings name it

#### Scenario: Malformed case
- **WHEN** a case file has no `stage`
- **THEN** loading fails with the file and the field

### Requirement: Deterministic evaluators are typed code
The system SHALL check the gate result, diff scope, ticket schema, finding schema and token budget with deterministic evaluators that call no model.

#### Scenario: Diff outside scope
- **WHEN** a build changes a file outside the ticket's declared scope
- **THEN** the scope evaluator fails the case and names the file

#### Scenario: Token budget
- **WHEN** a case uses more tokens than its configured budget
- **THEN** the budget evaluator fails the case with both numbers

### Requirement: Run records are the primary evidence
The system SHALL compute, from the run records already on disk and without any model call, the ticket count, first-pass rate, retries, escalation rate, approval rate and tokens per ticket for each model tier, SHALL show the count next to every rate, and SHALL refuse to rank tiers when a tier has fewer tickets than the configured minimum.

#### Scenario: Metrics from real runs
- **WHEN** `factory eval from-runs` runs over three changes
- **THEN** it prints the metrics per tier from the dispatch, ticket-state, gate and decision records and makes no `claude` call

#### Scenario: Too few tickets
- **WHEN** a tier has 6 tickets and the minimum is 20
- **THEN** the report shows the counts and states that there is not enough data, and gives no ranking

#### Scenario: Unknown tokens
- **WHEN** a worker log has no usage data
- **THEN** the tokens for that ticket are null and are left out of the sum, not counted as zero

### Requirement: Comparisons show flips and noise
The system SHALL compare two sets of tickets or two reports per ticket id, SHALL list pass-to-fail flips before fail-to-pass flips, SHALL run a case for the configured number of trials and mark it flaky when its trials disagree, and SHALL NOT count a flaky case as a flip.

#### Scenario: Regression listed first
- **WHEN** one ticket passed before and fails now, and another failed before and passes now
- **THEN** the comparison lists the first one first

#### Scenario: Flaky case
- **WHEN** a case passes in two of three trials
- **THEN** it is marked flaky and is not counted as a flip

### Requirement: Judged metrics are opt-in and advisory
The system SHALL run judged metrics only when `--judged` is given, SHALL ask the judge for structured output, SHALL retry once on a parse failure, SHALL refuse a configuration whose judge model equals the model under test, SHALL print the expected number of judge calls before starting, and SHALL NOT use a judged score to pass, fail or block a ticket or a merge.

#### Scenario: Default run makes no judge call
- **WHEN** `factory eval run` is given no `--judged` flag
- **THEN** no judged metric runs and no judge call is made

#### Scenario: Judged score does not gate
- **WHEN** a judged metric scores low
- **THEN** the report shows it as advisory and no ticket or merge decision changes

#### Scenario: Judge equals subject
- **WHEN** the judge model and the subject model are the same
- **THEN** the run is refused with both names

#### Scenario: Unparseable judge reply
- **WHEN** the judge reply is not valid structured output twice
- **THEN** the metric is recorded as errored, not as passed or failed

### Requirement: Models are parameters
The system SHALL take the subject model, effort and judge model for each case, stage and run from `factory.yaml` or the command line, SHALL let a command-line value override the file, and SHALL record the resolved values in the report.

#### Scenario: Override on the command line
- **WHEN** `factory eval --subject-model sonnet` is run and the file says `haiku`
- **THEN** the run uses `sonnet` and the report shows `sonnet`

#### Scenario: Unknown model
- **WHEN** a configured model is not in the list the CLI reports
- **THEN** the run is refused before any call and names the model

### Requirement: Reports are typed and comparable
The system SHALL write a typed report per run with pass rate, errored count and token use per model tier, and SHALL compare two reports and show the difference per case.

#### Scenario: Compare two tiers
- **WHEN** the same dataset is run on Haiku and on Sonnet
- **THEN** the comparison shows each tier's pass rate and tokens and the cases whose result differs

#### Scenario: Tokens unavailable
- **WHEN** a runner does not report tokens
- **THEN** the report stores null, not zero

### Requirement: Judged evals are bounded
The system SHALL cap the calls and tokens of a judged run by a configured limit, and SHALL stop and report what finished when the cap is reached.

#### Scenario: Cap reached
- **WHEN** the call cap is reached mid-run
- **THEN** the run stops, the report lists finished and skipped cases, and the exit code is non-zero
