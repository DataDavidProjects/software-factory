## ADDED Requirements

### Requirement: A run starts from the user's wish
The system SHALL start every run from a short statement of the user's wish, stored as the first artifact of the run, and SHALL NOT start planning without it.

#### Scenario: Wish captured
- **WHEN** a user starts the factory with a sentence describing what they want
- **THEN** the sentence is stored unchanged in `00_wish/wish.md` before any question is asked

### Requirement: One-question interview
The system SHALL clarify the wish by asking exactly one question at a time, SHALL wait for the answer before asking the next, and SHALL offer a recommended default for each question.

#### Scenario: Single question
- **WHEN** the interview needs two pieces of information
- **THEN** it asks the more important one first and asks the other only after the answer

#### Scenario: Recommended default
- **WHEN** a question is asked
- **THEN** it includes a recommended answer the user can accept in one word

### Requirement: Interview is short and bounded
The system SHALL cap the interview at a configured number of questions, SHALL skip any question whose answer is already known from the wish, the repository or earlier answers, and SHALL stop as soon as the brief fields are filled.

#### Scenario: Known answer skipped
- **WHEN** the repository's `AGENTS.md` already states the test command
- **THEN** the interview does not ask for it

#### Scenario: Cap reached
- **WHEN** the question cap is reached with fields still empty
- **THEN** the system lists the empty fields as assumptions to be tested instead of asking more

### Requirement: Interview produces a confirmed brief
The system SHALL write the answers into a brief holding the outcome, the user or actor, the success criteria, the constraints, the non-goals and the known risks, read it back, and require the user's confirmation before triage.

#### Scenario: Read-back
- **WHEN** the interview ends
- **THEN** the brief is shown and the run continues only after the user confirms or corrects it

### Requirement: Confidence check before building
The system SHALL, after the plan and before tickets are cut, list every assumption behind the plan with its evidence or its test, rate each as known, assumed or unknown, and return exactly one of `go`, `spike-first` or `ask-more`.

#### Scenario: Unknowns become spikes
- **WHEN** an assumption that the increment depends on is unknown
- **THEN** the result is `spike-first` and a time-boxed spike ticket for that assumption is created and run before any build ticket

#### Scenario: Missing information
- **WHEN** an unknown cannot be tested by code or a tool
- **THEN** the result is `ask-more` with the single question to ask the user

#### Scenario: Ready to build
- **WHEN** every assumption the increment depends on has evidence
- **THEN** the result is `go` and the report lists each assumption with its evidence

### Requirement: Confidence rests on evidence
The system SHALL NOT accept a confidence statement without evidence for each assumption, and SHALL treat an assumption backed only by an agent's statement as unknown.

#### Scenario: Unsupported confidence
- **WHEN** the planner states it is confident but an assumption has no stored evidence
- **THEN** that assumption is rated unknown and the result cannot be `go`

### Requirement: Spikes are time-boxed and discarded
The system SHALL give each spike a time and token box, SHALL keep its answer and evidence, and SHALL NOT merge the spike's code.

#### Scenario: Spike ends
- **WHEN** a spike finishes or reaches its box
- **THEN** the answer, the evidence and the decision it unlocks are stored, and the spike worktree is removed
