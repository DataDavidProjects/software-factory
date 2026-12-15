## 1. Wish, interview and brief

- [ ] 1.1 Write the interview stage prompt that delegates to the installed questioning skills with the one-question, recommended-default and question-cap rules; verify on three sample wishes that it never asks two questions at once and skips questions the repository already answers.
- [ ] 1.2 Implement the brief template with its six fields, the read-back and the confirmation; verify a brief with an empty field lists it as an assumption.

## 2. Confidence check and spikes

- [ ] 2.1 Implement the `assumptions.md` format, the evidence rule and the result function returning `go`, `spike-first` or `ask-more`; verify an assumption backed only by an agent statement is rated unknown.
- [ ] 2.2 Implement spike tickets with a time box and token box, answer capture and worktree removal; verify spike code is never merged.
- [ ] 2.3 Run the confidence check on the first increment from the walking skeleton (milestone 2); record whether it caught a wrong assumption the hand run found.

## 3. Triage

- [ ] 3.1 Implement the triage rules as a table of small named functions, in order (hold category, behaviour change, several areas, three or more acceptance criteria, design decision), returning `use-factory`, `do-directly` or `needs-clarification` with the matching rule; verify one test per rule and the default.
- [ ] 3.2 Implement the override with a recorded reason; verify the record names the person and the original result.
- [ ] 3.3 Calibrate the rules on ten past tasks from real projects, five that deserved a team flow and five that did not; record the misses and adjust the rules.

## 4. Increments

- [ ] 4.1 Implement the roadmap file, rolling-wave plan input (previous demo notes) and the one-increment-in-flight limit; verify a second plan is blocked while an increment is unfinished.
- [ ] 4.2 Implement the increment demo gate that runs all increment scenarios and stores the output before the next plan; verify the next plan waits.

## 5. Trial

- [ ] 5.1 Run wish to demo on one real small feature; record whether the confidence check caught an assumption that the hand run in milestone 0 also found.
- [ ] 5.2 Run `openspec validate --strict`, the full `make check`, and archive the change only after the owner approves.
