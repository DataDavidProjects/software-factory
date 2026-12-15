## Context

Milestone 5. The factory learns from its own runs. Signals are the person's decisions at the gates, the value outcome after merge and the run record. Evidence from the clippings: the Warp factory loop, AgentDevel (release engineering with flip-centered gating), the 123-round study (agents optimise what the evaluator measures), Reflexion and Voyager (lessons and skill libraries), and the Schmid talk on evals for skills. The brain-stack decision log supplies the ledger design.

## Goals / Non-Goals

**Goals:** repeated failures become proposals; a person decides each; approved changes ship as versioned release candidates gated on regressions; lessons reach the stage that needs them.

**Non-Goals:** letting the factory change its own gates, tests, lint, hold categories, permissions or configuration (always manual); population search or autonomous self-modification.

## Decisions

### D11. Feedback system

Signals, from strongest to weakest:

1. **Human decisions at the gates:** a plan rejected or edited, a merge refused, a reviewer verdict overturned. A person correcting the reviewer is the best label the factory gets.
2. **Outcome after merge:** a revert, or a follow-up fix ticket that names the ticket.
3. **Run record:** rejects, retries, escalations, gate failures, questions asked, wall time, per ticket and per stage.

The loop, run after each change or on demand:

1. **Collect:** build the retro input from the run record and gate decisions only.
2. **Critique:** an implementation-blind critic sees the rubric, the traces and the programmatic scores, not the stage prompts or code, and names failure modes without attributing causes.
3. **Diagnose:** a script groups failures by stage and symptom into a counted pattern list.
4. **Propose:** for patterns above a count threshold, a proposal is written: which prompt, skill, rubric, threshold or model choice to change, and the evidence. Each proposal is registered in a decision ledger by key, so a rejected or deferred proposal is never raised again.
5. **Approve:** a person decides each proposal. Nothing changes without that.
6. **Release:** an approved change becomes one release candidate on a single factory version line.
7. **Gate:** the candidate is run on the regression set of past tickets. Flips count: any pass-to-fail case blocks promotion, and fail-to-pass cases are the benefit. Average score alone never promotes.

Guards against the known failure of such loops: the factory never edits its own gates, tests, lint or type settings, hold categories or `factory.yaml` permissions; those changes are always manual. The regression set contains hidden cases the critic and builders do not see. An agent optimises what its evaluator measures, so the evaluator is changed only by a person, and the loop reports when its own proposals are mostly rejected, which signals a weak critic.

Lessons that are not factory changes, for example a recurring mistake on one ticket type, are written as short lessons into the reference file of the stage that needs them, after approval, so the next attempt starts with them. Skills the factory ships each get a small eval and are retired when the model passes without them.

## Risks / Trade-offs

- **The critic can be weak:** report the rate of rejected proposals; a high rate signals a weak critic.
- **A small regression set gives noisy flips:** the size needed is unknown and is measured in the first trial.
- **Overfitting to the evaluator:** keep a hidden subset the critic and builders never see, and let only a person change the evaluator.
