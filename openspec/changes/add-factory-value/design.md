## Context

Milestone 4. A passing gate and an approving review answer "does it work". An AI will still report value it never measured, so this change adds a separate stage that answers "is it worth keeping". It extends the brief from `add-factory-discovery` with a value hypothesis and a baseline.

## Goals / Non-Goals

**Goals:** value claims need measurements against a baseline; unmeasured claims are listed as unproven; a person decides keep, rework or drop; the share of increments shipped without value is reported.

**Non-Goals:** automatic reverts; changing the factory from the value result (milestone 5 consumes it).

## Decisions

### D15. Works is not valuable

The gate answers "does it work". A separate stage after the increment demo answers "is it worth keeping", because an AI will report a value it never measured.

- **Value hypothesis and baseline:** the brief names who benefits, what changes, the observable signal, today's baseline and the drop condition. The plan measures the baseline before building. Without a baseline the best possible value rating is `unproven`.
- **Claims ledger:** every value claim in the demo notes and pull request text is tagged evidenced (measured against the baseline), observed (seen running) or asserted (stated only). Asserted claims are printed as unproven.
- **Deterministic checks:** new code is reachable from a real entry point, scenario output differs from the baseline in the intended way, and nothing sits behind an off switch.
- **Skeptic pass:** a fresh session with no builder notes tries to falsify the value: is it used, does it change behaviour, would less do, did it grow past the brief (the deletion test).
- **Human value gate:** you try the real thing against the brief's success criteria and choose keep, rework or drop. With no evidenced claim the recommended default is drop.
- **After merge:** the signal is checked again after a configured period. A signal that matches the baseline records "shipped without value".
- **Report and learning:** the run report shows the share of increments rated `unproven` or `no-value`. The retrospective treats that rate as its main outcome metric, ahead of ticket pass rates, because a factory that ships verified but useless work is failing.

Ratings: `valuable`, `unproven`, `no-value`.

## Risks / Trade-offs

- **The skeptic is still a model** and can be fooled or can overreach. The human value gate and the post-merge recheck are the backstops; the first trial compares the stage's rating with the owner's.
- **Some value cannot be measured before building:** the rating is then capped at `unproven`, which is honest.
- **Recheck windows delay the verdict:** accepted; the increment is merged but marked pending.
