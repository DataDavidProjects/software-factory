## 1. Role table

- [ ] 1.1 Add the `roles` and `patterns` blocks to the config models with validation; verify an unknown field, a bad glob and a missing model each name the role.
- [ ] 1.2 Add the schema migration for existing `factory.yaml` files; verify an old file loads unchanged.

## 2. Guard

- [ ] 2.1 Implement the rule functions and the loop behind `factory guard --role`; verify one fixture per rule type blocks and one allows.
- [ ] 2.2 Implement fail-closed handling; verify an unknown role, a bad table and unreadable input exit with code 2.
- [ ] 2.3 Implement the read and shell checks for barriers; verify the tester, reviewer and builder cases of the spec.
- [ ] 2.4 Write each block to the signals log; verify a failed log write keeps the block.

## 3. Profiles

- [ ] 3.1 Write the six profiles as YAML with a typed loader; verify the shape and that no profile names a project, tool or stack.
- [ ] 3.2 Generate the agent files with their hook line from the table at install; verify the file changes when the table changes.

## 4. Retro

- [ ] 4.1 Implement the typed `proposals.json` loader; verify a proposal with no evidence or no quoted old line for a prompt change fails.
- [ ] 4.2 Verify the retro role cannot write any file except its two outputs.

## 5. Trial

- [ ] 5.1 Run one real change with the roles on; record the block counts, the tokens per role and the first-pass rate in `docs/environment.md`.
- [ ] 5.2 Run `openspec validate --strict` and `make check`; archive only after the owner approves.
