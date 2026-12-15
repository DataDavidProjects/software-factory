## 1. Value check

- [ ] 1.1 Add the value hypothesis (signal, baseline, drop condition) to the brief template and the interview; verify the plan stage refuses a brief without an observable signal.
- [ ] 1.2 Implement baseline capture in the plan stage with stored evidence; verify a missing baseline caps the rating at `unproven`.
- [ ] 1.3 Implement the claims ledger that tags value claims as evidenced, observed or asserted; verify an unmeasured "faster" claim is listed as unproven.
- [ ] 1.4 Implement the reachability and no-op checks (entry-point reach, scenario diff against baseline, off-switch scan); verify a dead feature is flagged.
- [ ] 1.5 Write the skeptic prompt and run it in a fresh session; verify its inputs hold no builder notes and that on a seeded useless feature it argues for drop.
- [ ] 1.6 Implement the human value gate with drop as the default when no claim is evidenced; verify the override is recorded.
- [ ] 1.7 Implement the post-merge signal recheck and the shipped-without-value rate in the run report; verify a signal equal to baseline is counted.

## 2. Trial

- [ ] 2.1 On the first increment from the walking skeleton (milestone 2), rate the result by hand and compare it with the stage's rating; record where the stage was wrong.
- [ ] 2.2 Run `openspec validate --strict`, the full `make check`, and archive the change only after the owner approves.
