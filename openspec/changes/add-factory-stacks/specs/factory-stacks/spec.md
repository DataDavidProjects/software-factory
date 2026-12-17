## ADDED Requirements

### Requirement: The knowledge root is a parameter
The system SHALL read the practices root from the command line, then from the environment variable named in `knowledge.env`, then from `knowledge.root`, SHALL contain no practices path in code, and SHALL stop a run that needs practices when no valid root resolves.

#### Scenario: Command line beats file
- **WHEN** `--knowledge-root` is given and `knowledge.root` names another folder
- **THEN** the run uses the command-line folder and the manifest records it

#### Scenario: No valid root
- **WHEN** a stack names practices and the resolved root does not exist
- **THEN** the run stops before any worker starts and names the stack and the path

#### Scenario: No stacks declared
- **WHEN** `factory.yaml` declares no stacks and no knowledge root
- **THEN** the run behaves exactly as before this change

### Requirement: Components are reusable technology units
The system SHALL load a `components` block in which each component has a kind (language, framework, library, tool, architecture, infrastructure or data) and a list of practice paths relative to the knowledge root, SHALL reject an unknown kind, unknown keys and a practice path that does not exist under the root, and SHALL allow one component to be used by many stacks.

#### Scenario: Language is a component
- **WHEN** `python` is declared with kind `language`
- **THEN** it can be listed by any number of stacks and is not itself a stack

#### Scenario: Missing practice path
- **WHEN** a component lists a practice path that is not under the knowledge root
- **THEN** loading fails and names the component and the path

### Requirement: A stack combines components
The system SHALL load a `stacks` block in which each stack lists at least one component, the files it owns, its gate commands, its agent overrides and an `enabled` flag, SHALL reject unknown keys, an unknown component, an empty component list and overlapping `owns` globs between stacks, and SHALL default `enabled` to false.

#### Scenario: Unknown component
- **WHEN** a stack lists a component that is not declared
- **THEN** loading fails and names the stack and the component

#### Scenario: Overlapping stacks
- **WHEN** two stacks own a file through different globs
- **THEN** loading fails and names both stacks and the glob

#### Scenario: Precedence by order
- **WHEN** a stack lists `[python, fastapi]` and two pages disagree
- **THEN** the worker prompt tells the worker that the later component, `fastapi`, wins

### Requirement: Practices are indexed from markdown folders
The system SHALL read practices through a port that lists the markdown pages of a folder with their title, description and confidence, SHALL skip pages whose confidence is below `min_confidence`, and SHALL NOT write to the knowledge root.

#### Scenario: Low-confidence page
- **WHEN** a page front matter says `confidence: assumption` and `min_confidence` is `fact`
- **THEN** the page is left out of the index and the manifest lists it as skipped

#### Scenario: Plain folder
- **WHEN** the folder holds markdown files with no front matter
- **THEN** the pages are indexed by file name and included

### Requirement: Each run snapshots its practices
The system SHALL copy the practice pages of the stack's components into the run folder with a manifest of source root, component, page path, content hash and size, SHALL limit the copy to `max_practice_pages` and `max_practice_bytes`, and SHALL record the manifest hash in every dispatch record of that stack.

#### Scenario: Reproducible run
- **WHEN** a page in the knowledge root changes after the run started
- **THEN** the run keeps using the snapshot and the manifest hash is unchanged

#### Scenario: Page limit
- **WHEN** the stack selects more pages than `max_practice_pages`
- **THEN** the snapshot stops at the limit, the manifest lists the left-out pages and the run reports the cut

### Requirement: The stack dev agent has a written contract
The system SHALL build a stack worker prompt from a YAML file with the parts job, toolbox, rules, check and feedback, SHALL give the worker the practice index and the stack gate commands and not the full page text, and SHALL ask the worker to report the practices it used and the practices it found unclear.

#### Scenario: Worker prompt
- **WHEN** a ticket in the `fastapi-service` stack is dispatched
- **THEN** the prompt lists the local practice files and the stack gate commands, and no prompt text is written in code

#### Scenario: Unclear practice
- **WHEN** the worker reports an unclear practice
- **THEN** the result file keeps it under `practices_unclear` for a person to read

### Requirement: A disabled stack uses the generic agent
The system SHALL use the generic build agent for a ticket whose stack is disabled or `generic`, SHALL still label the ticket with the stack, and SHALL use the stack agent only when `enabled` is true.

#### Scenario: Stack off
- **WHEN** a ticket belongs to a stack with `enabled: false`
- **THEN** the dispatch uses the generic profile and the record names the stack as disabled

#### Scenario: Stack on
- **WHEN** the stack has `enabled: true`
- **THEN** the dispatch uses the stack profile and records the profile and the manifest hash
