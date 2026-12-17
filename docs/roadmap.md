# Roadmap

Each milestone is small, shippable and ends with a trial a person sees before the next one starts. Milestone 0 produces knowledge and is not an OpenSpec change; milestones 1 to 7 are OpenSpec changes in `openspec/changes/`, archived in order because later changes modify capabilities created by earlier ones.

| M | Name | What it proves | Change |
|---|---|---|---|
| 0 | Prove it | the headless worker baseline works alone on the subscription; plugin mechanics work; a hand-run increment teaches what the gates must check; Orca is mapped as an optional extra | none (`docs/milestone-0.md`) |
| 1 | Install | the factory installs as a plugin into existing repos and upgrades on its own release line, gated by validation and evals | `add-factory-plugin` |
| 2 | Thin skeleton | plan, tickets, build and gate run end to end on the headless worker baseline with nothing but `claude`; two loop guards end repeats in escalation; roles are profiles | `add-factory-core` |
| 2b | Evals | pass rate and token use per model tier are measured on the subscription, with models as parameters; regressions show before they ship | `add-factory-evals` |
| 3 | Hardening | optional Orca and `claude --bg` runners picked by `auto`, a live status and the remaining guards, without changing any stage | `add-factory-hardening` |
| 4 | Evidence and review | "done" means evidenced; tests stage and independent review | `add-factory-evidence-review` |
| 5 | Discovery | wish, one-question interview, triage, confidence check, rolling increments | `add-factory-discovery` |
| 6 | Value | "works" is separated from "worth keeping" | `add-factory-value` |
| 7 | Feedback | the factory proposes its own improvements, a person decides | `add-factory-feedback` |

## How it grows

Each milestone adds one capability on top of a working system and ends with a trial a person sees. The first real feature through milestone 2 decides what hardening and the later milestones need, so they are built from measured need.

Later, not yet specified: **specialised roles.** Each stage's worker is already a profile of model, effort, skills and context (milestone 2). A future change gives chosen roles their own installed skills and their own slice of context, such as a security reviewer or a database specialist, without changing the pipeline.

## Order and overlap

- Milestone 0 has two tracks (`docs/milestone-0.md`). The blocking track is short (about a day); the research track runs alongside milestones 1 and 2.
- Milestone 1 can start as soon as the plugin mechanics tasks pass; milestone 2 starts when the runner and subscription tasks pass.
- Milestone 2 is deliberately thin: one runner, the pipeline, the gate, the run record and two guards. Milestone 3 adds visibility and optional runners once a real feature has run.

## Rule for every milestone

Code is written only for steps that hurt when done by hand. A milestone is done when its trial has been seen by the owner and `openspec validate --strict` passes.
