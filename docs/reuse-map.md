# Reuse map (researched 2026-12-15)

Sources: the project pages read by three subagents; third-party comparison lists are marked vendor-written where they are. Star counts and licenses are as stated there and are rechecked in task group 1.

| Need | Use | Why |
|---|---|---|
| Workers, models, DAG, worktrees, gates | **headless `claude -p` workers** (baseline, needs only `claude`); **Orca** and `claude --bg` (optional adapters, chosen by `auto`) | Orca launches `claude` under the claude.ai login, so it uses the subscription and adds worktrees, a `--deps` task graph, a visible multi-worker UI and decision gates. It is not required: the factory supplies those features itself on the baseline. Agent Orchestrator (Apache-2.0, 15.9k stars), Vibe Kanban, Claude Squad, Emdash and Baton overlap and are not adopted. |
| Specs | **OpenSpec** (installed, Thoughtworks Radar lists it) | Already in use by the owner. Spec Kit and BMAD are heavier or greenfield-leaning. |
| Stage know-how | **Installed skills**: superpowers (TDD, writing-plans, subagent-driven-development, code review), mattpocock (tdd, grilling), gstack (plan-eng-review, review, qa), `openspec-*`, `jira-tickets` | Stage prompts delegate to these instead of re-writing them. |
| Context discipline | **icm-architect** (installed, MIT method) | Stage contracts and link check; token efficiency. |
| Reference factories | **open-factory** and **zazencodes software-factory**: one-skill orchestrators with roles, hidden scenarios, fresh checkers and retry caps | Copy useful parts if the license allows, otherwise reimplement the pattern. |
| Pipeline patterns | **SWE-AF** (Apache-2.0, public beta): per-role model map, FIX/APPROVE/BLOCK verdicts, issue advisor that retries, splits or escalates, dependency-sorted issue DAG. **Bernstein** (Apache-2.0): goal, planner, task graph, verify (lint, types, tests), then merge. | Borrow the patterns. SWE-AF needs the AgentField control plane, so it is not run as is. |
| Workflow as YAML | **Microsoft Conductor** (MIT): YAML multi-agent workflows with parallel groups and routing | Candidate to define the pipeline instead of custom Python; its auth model is unverified. |

We own the factory. Third-party factories are never a runtime dependency: a useful file or prompt is copied into this repository after the license is read in the source repository, with its notice kept in `NOTICE`, or the pattern is reimplemented when the license is missing or incompatible (ideas are free, code is not). The reuse spike (tasks M0.6 and M0.7) decides copy, reimplement or skip for `open-factory`, the `zazencodes` factory, Bernstein and Conductor against five criteria: runs the `claude` CLI on a subscription, works beside Orca, supports a per-stage model, supports an escalate outcome, and has an active maintainer. The result goes into `docs/reuse-decisions.md`. `open-factory` is reported as MIT and `zazencodes` as GPL-3.0 (unconfirmed from the license files), so `zazencodes` is read for ideas only and nothing is copied from it. Neither enforces its gates in code, so the gate is reimplemented as scripts and hooks.

## Rules

- We own the factory. Nothing third-party is a runtime dependency.
- A file or prompt is copied only after its license is read in the source repository, with an entry in `NOTICE`. Without a license, or with an incompatible one, the pattern is reimplemented.
- Reference factories `open-factory` and `zazencodes software-factory`: licenses are read from the license files in the spike. GPL code is never copied into this repository.
- Release practice is reimplemented from `superpowers` (MIT): one version file, a bump script with a drift audit, structure tests and separate behavior evals.
- Claude Managed Agents is API-billed and not documented to run plugin hooks, so it is never a runtime dependency. Its concepts (agent, environment and session split; versioned agent config; rubric with a separate grader and an iteration cap; a budget that pauses a run; typed events) are free to reimplement.
