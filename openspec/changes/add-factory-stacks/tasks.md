## 1. Knowledge root and practices

- [ ] 1.1 Add the `knowledge` block to the config models with the resolution order (command line, environment variable, file); verify each source wins in order and that code holds no practices path.
- [ ] 1.2 Define the `PracticeSource` port and the markdown-folder adapter with front matter fields and `min_confidence`; verify the second brain Python folder and a plain folder both index, and low-confidence pages are skipped and listed.
- [ ] 1.3 Implement the snapshot with the manifest and page and byte limits; verify a source change after the start leaves the snapshot unchanged and a limit cut is reported.

## 2. Stack declaration

- [ ] 2.1 Add the `components` block (kind, practice paths) and the `stacks` block (component list, `owns`, gates, agent, `enabled`) with validation as a rule table (unknown keys or kind, unknown component, empty component list, overlapping `owns`, missing practice path, empty gate command); verify each rule names the stack or component.
- [ ] 2.2 Add the schema 3 migration (`knowledge`, `components`, `stacks`) with the confirmed upgrade; verify a schema 2 project is unchanged unless the user approves.

## 3. Ticket stack selection

- [ ] 3.1 Add the `stack` ticket field and the derivation from owned files; verify derived, explicit, spanning, unknown and no-match cases.
- [ ] 3.2 Wire the stack rules into the ticket check; verify the failure messages name the ticket, the files and the declared stacks.

## 4. Stack dev agent and gate

- [ ] 4.1 Write the stack worker prompt as YAML with the five parts and a typed loader; verify no prompt text is in code and the practice index and gate commands are rendered.
- [ ] 4.2 Derive the stack profile from the build profile with the stack overrides; verify a disabled stack uses the generic profile and an enabled one uses the stack profile.
- [ ] 4.3 Run the stack gate commands after the global gate and record the stack and manifest hash in the dispatch record; verify a failing stack command counts toward the repeat-failure guard.
- [ ] 4.4 Add the doctor checks for the knowledge root, each component and each stack; verify a missing root is a warning for a disabled stack and a failure for an enabled one.

## 5. Stack comparison from run records

- [ ] 5.1 Record the stack, the agent used (stack or generic) and the manifest hash on every ticket record; verify a disabled stack is recorded as generic.
- [ ] 5.2 Add `--by stack` to `factory eval from-runs` with both arms and the counts; verify it makes no model call and shows "not enough data" below the minimum.
- [ ] 5.3 Implement the enable rule report with each condition shown and `enabled` left unchanged; verify a helping and a non-helping stack.
- [ ] 5.4 Collect `practices_used` and `practices_unclear` per stack with counts; verify a repeated unclear page is listed with its count.

## 6. Trial

- [ ] 6.1 Declare the components `python`, `fastapi` and `hexagonal` and the stack `fastapi-service` from the owner's second brain, add the stack's gate commands, and run at least 10 real or replayed tickets with each arm; record the run-record comparison in `docs/environment.md`.
- [ ] 6.2 Write the enable rule and the result into `docs/`; verify the stack stays disabled if the rule is not met or the sample is small.
- [ ] 6.3 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
