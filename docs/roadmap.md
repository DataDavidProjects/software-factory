# Roadmap

Each milestone is small, shippable and ends with a trial a person sees before the next one starts. Milestone 0 produces knowledge and is not an OpenSpec change; milestones 1 to 7 are OpenSpec changes in `openspec/changes/`, archived in order because later changes modify capabilities created by earlier ones.

| M | Name | What it proves | Change |
|---|---|---|---|
| 0 | Prove it | the headless worker baseline works alone on the subscription; plugin mechanics work; a hand-run increment teaches what the gates must check; Orca is mapped as an optional extra | none (`docs/milestone-0.md`) |
| 1 | Install | the factory installs as a plugin into existing repos and upgrades on its own release line, gated by validation and evals | `add-factory-plugin` |
| 2 | Thin skeleton | plan, tickets, build and gate run end to end on the headless worker baseline with nothing but `claude`; two loop guards end repeats in escalation; roles are profiles | `add-factory-core` |
| 2b | Evals | pass rate, retries and token use per model tier come from real run records at no extra model cost; a judge is opt-in and advisory; regressions show as flips | `add-factory-evals` |
| 2c | Stacks | the factory states its stack (a combination of components such as language, framework and architecture); each stack has a dev agent fed from a configurable knowledge folder and checked by its own gates; it is enabled only if an eval shows a gain | `add-factory-stacks` |
| 2d | Signals | factory runs are recorded passively, with no question to the user; a miner proposes eval cases from real failures and a person approves them | `add-factory-signals` |
| 2e | Roles | each role acts only inside limits set in `factory.yaml` and enforced by one generic guard hook; a retro role proposes changes with evidence and never edits | `add-factory-roles` |
| 3 | Hardening | optional Orca and `claude --bg` runners picked by `auto`, a live status and the remaining guards, without changing any stage | `add-factory-hardening` |
| 4 | Evidence and review | "done" means evidenced; tests stage and independent review | `add-factory-evidence-review` |
| 5 | Discovery | wish, one-question interview, triage, confidence check, rolling increments | `add-factory-discovery` |
| 6 | Value | "works" is separated from "worth keeping" | `add-factory-value` |
| 7 | Feedback | the factory proposes its own improvements, a person decides | `add-factory-feedback` |

## How it grows

Each milestone adds one capability on top of a working system and ends with a trial a person sees. The first real feature through milestone 2 decides what hardening and the later milestones need, so they are built from measured need.

Each stage's worker is a profile of model, effort, skills and context (milestone 2). Milestone 2c gives each declared stack its own dev agent profile and practices. Reviewer specialists, such as security or database, wait for milestone 4.

## Order and overlap

- Milestone 0 has two tracks (`docs/milestone-0.md`). The blocking track is short (about a day); the research track runs alongside milestones 1 and 2.
- Milestone 1 can start as soon as the plugin mechanics tasks pass; milestone 2 starts when the runner and subscription tasks pass.
- Milestone 2 is deliberately thin: one runner, the pipeline, the gate, the run record and two guards. Milestone 3 adds visibility and optional runners once a real feature has run.

## Rule for every milestone

Code is written only for steps that hurt when done by hand. A milestone is done when its trial has been seen by the owner and `openspec validate --strict` passes.
