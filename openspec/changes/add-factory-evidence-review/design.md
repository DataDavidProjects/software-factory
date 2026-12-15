## Context

Milestone 2. It adds the tests stage, the evidence rules and the model review on top of the walking skeleton from `add-factory-core`. The aim is that "done" means evidenced: AI often says something works when it does not, so the factory runs the checks, exercises the running app and uses fresh sessions that did not write the code. Evidence from the clippings: open-factory (fresh checkers, hidden scenarios, no weakening of checks) and the 123-round self-improvement study (agents optimise exactly what the evaluator measures).

## Goals / Non-Goals

**Goals:** a claim counts only with factory-captured evidence; the reviewer cannot approve past a failed gate; builders cannot see or weaken the checks.

**Non-Goals:** judging whether the work is valuable (milestone 4); changing the factory from feedback (milestone 5).

## Decisions

### D13. Evidence, not claims

AI often says that something works when it does not. The factory treats a claim as untrusted until evidence backs it.

- **The factory runs the checks, the agent does not report them.** The gate executes the configured commands itself in the ticket worktree and stores the exit code and output. A builder's `result.md` that says "tests pass" is ignored unless the stored gate record agrees.
- **Run it, do not read it.** For anything with behaviour, the verifier starts the application and executes each acceptance scenario against it, and stores the output, a screenshot or a response body.
- **A different session verifies.** The verifier and the reviewer are fresh sessions that did not write the code and never see the builder's notes.
- **Tests must be able to fail.** The gate runs the new tests against the code before the change (they must fail) and after it (they must pass). A test that passes both ways proves nothing and fails the gate.
- **Mutation spot check:** for a small sample of changed functions, the gate flips a condition and requires at least one test to fail. A surviving mutation is reported to the reviewer.
- **Flaky is not passed:** a check that gives different results on rerun is reported as flaky, not passed.
- **Done means evidenced:** the ticket's done state requires the stored gate record, the scenario output and the verdict. Missing evidence is a failure, not a pass.

### D5. Review is two layers with three outcomes

1. **Gate (deterministic):** the project's configured commands for tests, types and lint, plus a check that changed files stay inside the ticket's owned files. Any failure sends the ticket back to build with the log. The model reviewer never sees a ticket that failed the gate.
2. **Review (model):** judges intent, acceptance criteria and UX against the spec. Outcomes are `approve`, `reject` with notes, or `escalate` to a human. A reject returns to build, up to a configured retry cap, then escalates.

The reviewer defaults to the plan's model but runs in a fresh session with no access to the builder's notes. The agent port allows a different family later to reduce shared blind spots.

## Risks / Trade-offs

- **Added cost per ticket:** mutation checks, scenario runs and fresh sessions use more of the subscription. The mutation sample size is tuned after the first trial.
- **Shared blind spots between planner and reviewer:** mitigated by the deterministic gate first, a fresh session and hidden scenarios; the agent port allows a different family later.
- **The reviewer model can still be wrong:** calibrate it on a small set of known-good and known-bad tickets before first use and record its false-approve rate.
- **Hidden scenarios are hidden by convention, not by a sandbox:** acceptable for a first version, stated in the docs.
