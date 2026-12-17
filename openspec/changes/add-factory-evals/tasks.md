## 1. Foundations

- [x] 1.1 Pin `pydantic-evals` and `deepeval`, read their current docs, and record the exact custom-judge signatures in `docs/environment.md`; verify a stub judge runs in each library with no API key set.
- [x] 1.2 Implement the subscription guard for evals (`forbid_env`, login check); verify an API key stops the run before any call.
- [x] 1.3 Implement the `evals` block in `factory.yaml` with validation and the resolution order (command line, stage, subject); verify an override, an unknown model and a missing judge each give the specified result.

## 2. Judge

- [x] 2.1 Implement `JudgePort` and the `claude -p` adapter with structured output and one retry; verify a valid reply, a malformed reply twice (errored) and a missing CLI.
- [x] 2.2 Wrap the port for DeepEval and for pydantic-evals; verify neither library can build an evaluator without the judge.
- [x] 2.3 Enforce judge independence; verify equal judge and subject are refused.

## 3. Datasets and evaluators

- [x] 3.1 Implement the typed dataset loader and the case format with seeded defects; verify a malformed case names the file and field.
- [x] 3.2 Implement the deterministic evaluators: gate result, diff scope, ticket schema, finding schema, token budget; verify each passes and fails on fixtures.
- [x] 3.3 Write the judge rubrics for ticket quality and review recall as YAML with a typed loader; verify no prompt text is inline.
- [x] 3.4 Implement the two judged metrics; verify a seeded bug is found by a good review and missed by an approving one.

## 4. Runs and reports

- [x] 4.1 Implement `factory eval` over the runner port with the call and token caps; verify a cap stops the run and lists skipped cases.
- [x] 4.2 Implement the typed report and `factory eval compare`; verify null tokens stay null and differing cases are listed.
- [x] 4.3 Extend `factory doctor` with the eval dependencies as information; verify missing libraries are not a failure.

## 5. Trial (first judged trial, done)

- [x] 5.1 Write 5 to 10 seeded cases and run them on Haiku and on Sonnet; verify the comparison shows pass rate and tokens per tier.
- [x] 5.2 Change one role-profile prompt and rerun; verify the comparison shows the regression or the gain.

## 6. Run records as the primary evidence

- [x] 6.1 Implement the run-record reader (dispatch, ticket state, gate, decision and worker-log records) behind a port; verify it reads a stored run and tolerates a missing worker log.
- [x] 6.2 Implement `factory eval from-runs` with the per-tier metrics, the counts and the `min_tickets` rule; verify it makes no `claude` call, null tokens stay null and a small tier gets no ranking.
- [x] 6.3 Implement the per-ticket comparison with flips listed pass-to-fail first and an `--against` second set of changes; verify a regression and a fix.

## 7. Judged metrics become opt-in

- [x] 7.1 Make judged metrics run only with `--judged`, print the expected call count first and mark every judged result advisory; verify a default run makes no judge call and a low score changes no decision.
- [x] 7.2 Add `--trials N` with the flaky mark; verify a case that disagrees across trials is not counted as a flip.
- [x] 7.3 Lower the judged defaults to `max_judge_calls: 12` and `max_tokens: 600000`; verify the config validates them.

## 8. Close

- [ ] 8.1 Record the run-record metrics for the M2 trial and the first real tickets in `docs/environment.md`.
- [ ] 8.2 Run `openspec validate --strict` and the full `make check`; archive the change only after the owner approves.
