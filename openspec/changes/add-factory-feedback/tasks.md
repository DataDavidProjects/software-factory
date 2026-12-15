## 1. Feedback system

- [ ] 1.1 Record human decisions at the plan gate, the merge gate and escalations, including overturned reviewer verdicts; verify the disagreement record carries both verdicts and the reason.
- [ ] 1.2 Implement the retro input builder that reads only the run record and gate decisions; verify the critic input contains no stage prompts or factory code.
- [ ] 1.3 Implement the diagnosis script that counts failures by stage and symptom and applies the proposal threshold; verify one failure gives no proposal and the threshold gives one.
- [ ] 1.4 Implement the proposal ledger with stable keys and statuses open, accepted, rejected, deferred and done, reusing the brain-stack decision-log design; verify a rejected key is never raised again.
- [ ] 1.5 Implement the manual-only rule for proposals that touch gates, tests, lint, hold categories, permissions or `factory.yaml`; verify none is applied automatically.
- [ ] 1.6 Implement the versioned release candidate and the regression run with flip counting; verify any pass-to-fail case blocks promotion even when the average rises.
- [ ] 1.7 Build the regression set from past tickets, with a hidden subset the critic and builders cannot read; verify the hidden subset is excluded from their inputs.
- [ ] 1.8 Add approved lessons to the reference file of the stage they concern; verify they load only through that stage's contract.
- [ ] 1.9 Add a small eval for each shipped stage skill and the retirement report; verify the report flags a skill whose eval passes without it.

## 2. Trial

- [ ] 2.1 Run one retrospective on the records of the earlier trials and compare its proposals with the owner's own list of what went wrong; record the difference.
- [ ] 2.2 Run `openspec validate --strict`, the full `make check`, and archive the change only after the owner approves.
