# Glossary

| Term | Meaning |
|---|---|
| Wish | The user's one-sentence starting point. |
| Brief | The confirmed outcome, actor, success criteria, value hypothesis, constraints and non-goals. |
| Increment | The next small, evidenced slice of the brief; only the next one is planned in detail. |
| Stage | One step of the pipeline with a `CONTEXT.md` contract and a `check.md` verdict. |
| Ticket | A small `.md` file with at most five acceptance criteria, owned files and dependencies. |
| Worker | One agent session running one ticket in its own worktree. |
| Gate | The deterministic check the factory runs itself; no model decides it. |
| Hook | A plugin-level script that blocks a "done" claim until the gate passes. |
| Review | An independent model session that approves, rejects or escalates a ticket. |
| Spike | A time-boxed experiment whose answer is kept and whose code is discarded. |
| Limit | A configured cap (workers, retries, turns, minutes, budget estimate); reaching it pauses the run. |
| Guard | A configured rule that detects a loop or stall and escalates, pauses or stops. |
| Escalate | Hand the ticket or run to a person with the evidence. |
| Value check | The stage that tests whether a working result changed the signal against its baseline. |
| Run record | The append-only typed events and decisions from which status and reports are derived. |
| Plugin | The installable, versioned unit: skills, agents, hooks and `bin/factory`. |
| Pin | The factory version or commit a project accepts, stored in `factory.yaml`. |
