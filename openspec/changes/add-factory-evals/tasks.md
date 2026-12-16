## 1. Foundations

- [ ] 1.1 Pin `pydantic-evals` and `deepeval`, read their current docs, and record the exact custom-judge signatures in `docs/environment.md`; verify a stub judge runs in each library with no API key set.
- [ ] 1.2 Implement the subscription guard for evals (`forbid_env`, login check); verify an API key stops the run before any call.
- [ ] 1.3 Implement the `evals` block in `factory.yaml` with validation and the resolution order (command line, stage, subject); verify an override, an unknown model and a missing judge each give the specified result.

## 2. Judge

- [ ] 2.1 Implement `JudgePort` and the `claude -p` adapter with structured output and one retry; verify a valid reply, a malformed reply twice (errored) and a missing CLI.
- [ ] 2.2 Wrap the port for DeepEval and for pydantic-evals; verify neither library can build an evaluator without the judge.
- [ ] 2.3 Enforce judge independence; verify equal judge and subject are refused.

## 3. Datasets and evaluators

- [ ] 3.1 Implement the typed dataset loader and the case format with seeded defects; verify a malformed case names the file and field.
- [ ] 3.2 Implement the deterministic evaluators: gate result, diff scope, ticket schema, finding schema, token budget; verify each passes and fails on fixtures.
- [ ] 3.3 Write the judge rubrics for ticket quality and review recall as YAML with a typed loader; verify no prompt text is inline.
- [ ] 3.4 Implement the two judged metrics; verify a seeded bug is found by a good review and missed by an approving one.

## 4. Runs and reports

- [ ] 4.1 Implement `factory eval` over the runner port with the call and token caps; verify a cap stops the run and lists skipped cases.
- [ ] 4.2 Implement the typed report and `factory eval compare`; verify null tokens stay null and differing cases are listed.
- [ ] 4.3 Extend `factory doctor` with the eval dependencies as information; verify missing libraries are not a failure.

## 5. Trial

- [ ] 5.1 Write 5 to 10 seeded cases and run them on Haiku and on Sonnet; verify the comparison shows pass rate and tokens per tier.
- [ ] 5.2 Change one role-profile prompt and rerun; verify the comparison shows the regression or the gain.
- [ ] 5.3 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
