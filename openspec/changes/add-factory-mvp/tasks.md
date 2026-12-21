## 1. Build

- [x] 1.1 Remove the old engine, evals, release tooling, specs and changes; verify the plugin validates with `claude plugin validate --strict`.
- [x] 1.2 Add the role table, the rules and the guard; verify with `uv run pytest` (28 tests) and `mypy --strict`.
- [x] 1.3 Add the six role agents and the `/factory:slice` skill.
- [x] 1.4 Verify the guard blocks a builder edit inside a real subagent and logs the event.

## 2. Trial

- [ ] 2.1 Run one real slice through `/factory:slice`; record the block counts and what the user corrected.
- [ ] 2.2 Run the retro; verify each proposal cites evidence.
- [ ] 2.3 Decide from the trial what, if anything, to add back (evals, stacks, signals).
