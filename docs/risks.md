# Risks and open decisions

## Open risks

- Not everyone has Orca. Mitigation: the first runner needs only `claude`, Orca arrives later as an optional adapter picked by `auto`, and one contract test suite keeps the runners equivalent. Cost: the factory implements the task graph, gates and worktree handling itself.
- An Orca worker bills the subscription only if the selected Orca account is the claude.ai login. Mitigation: `factory doctor` and the run guard check the selected account and refuse an API key; M0.2 confirms it once.
- A swarm can exhaust a subscription window. Mitigation: parallel and retry caps.
- Neither reference factory has been run; both are third-party, unreviewed and of unknown license. Copy only after reading the license.
- Haiku may be too weak for some tickets. Mitigation: per-ticket model override and escalation.
- The triage rules and the regression-set size are first guesses.
- The mutation spot check and scenario runs add cost per ticket.

## Decisions still needed

- Which small real feature, in which project, is the first increment (milestone 0).
- Whether the milestone 0 comparison (M0.17) shows a case where `auto` should prefer `claude --bg` over the baseline.
