## Context

`dimora` enforces six roles with one 176-line shell hook that has a case per role and hard-coded patterns for its own tests, specs and database. The factory already has role profiles (model, effort, skills) from milestone 2 and a typed config loader. See proposal.md for the motivation.

## Goals / Non-Goals

**Goals:** the same enforcement as `dimora`, with all patterns in config, tested in Python.
**Non-Goals:** mutation review, the test lock hash, three-model review, and any model-based check. Milestone 4 owns those.

## Decisions

### R1: A table and one loop, not a case per role
The guard builds the rule list for a role from the table and loops over it once. Each rule type is one small function: `write_allowed`, `read_denied`, `command_denied`. The `if` ladder of the shell script does not return.

### R2: Rule types
| Rule | Fields | Blocks when |
|---|---|---|
| `write_allow` | globs | a write tool targets a path outside the list |
| `write_deny` | globs | a write tool targets a path in the list |
| `read_deny` | globs | a read tool or a shell word matches |
| `command_deny` | regex | a shell command matches |

Shell checks use the same globs on the words of the command. This is a heuristic, as in `dimora`. A determined worker can get around it, so the gate still checks the diff afterward.

### R3: Named pattern sets
`factory.yaml` defines sets such as `tests`, `specs` and `env` once. Roles refer to them by name. The set `tests` comes from the stack, so the guard stays generic.

### R4: Fail closed
An unknown role, a bad table or unreadable input blocks the call. A failed log write never changes a decision.

### R5: Wiring
The role profile adds `hooks: PreToolUse: factory guard --role <name>` to the agent file at install. The install step writes the file from the table, so one table drives both.

### R6: Retro output
The retro role keeps the `dimora` fields and adds one rule: a proposal for a prompt or role change must quote the old line and the new line. The load step checks the evidence list is not empty. A person applies a proposal. The tool never does.

## Risks / Trade-offs

- **Shell heuristics.** A path hidden in a script escapes the check. Mitigation: the gate checks the diff, and `wall_block` counts show how often the guard fires.
- **Too many blocks.** A strict table can stall a worker. Mitigation: the block reason names the rule, and the retro reads the counts.
- **Cost.** Six roles cost more tokens. Mitigation: each role starts disabled and an eval decides, as in `add-factory-stacks`.
