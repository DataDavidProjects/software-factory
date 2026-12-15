# Roadmap

Each milestone is small, shippable and ends with a trial that a person sees before the next one starts. Milestone 0 is not an OpenSpec change because it produces knowledge, not product behaviour. Milestones 1 to 5 are OpenSpec changes in `openspec/changes/`, archived in order.

| M | Name | What it proves | Change |
|---|---|---|---|
| 0 | Prove it | Orca workers use the subscription; what to copy from reference factories; what a hand-run increment teaches | none (this file) |
| 1a | Plugin shell | the factory installs as a plugin into existing repos and upgrades on its own release line, gated by validation and evals | `add-factory-plugin` |
| 1b | Walking skeleton | plan, tickets, build, gate run end to end on Claude | `add-factory-core` |
| 1c | Guardrails | a run is watchable and loops end in escalation | `add-factory-guardrails` |
| 2 | Evidence and review | "done" means evidenced; tests stage and independent review | `add-factory-evidence-review` |
| 3 | Discovery | wish, one-question interview, triage, confidence check, rolling increments | `add-factory-discovery` |
| 4 | Value | "works" is separated from "worth keeping" | `add-factory-value` |
| 5 | Feedback | the factory proposes its own improvements, a person decides | `add-factory-feedback` |

Milestone 0 is short and can run alongside the start of milestone 1: the premises check takes about an hour, and the reuse spike and the hand-run increment inform the stages, not the distribution shell. Archive order is 1, 2, 3, 4, 5, because later changes modify capabilities created by earlier ones.

## Milestone 0 tasks

Run these before archiving anything. Record results in `docs/`.

### Premises

- [ ] M0.1 Record the installed versions of `orca`, `openspec`, `claude`, Python and `uv` in `docs/environment.md`; verify each command runs and note any missing one.
- [ ] M0.2 Start one throwaway Orca worker with `--agent claude --model <haiku id> --effort low` in a scratch worktree and confirm from the Anthropic Console or the CLI's own usage output whether it consumed subscription limits or API credit; record the evidence and stop the project if it bills an API key.
- [ ] M0.3 Record the Claude model ids and effort levels Orca accepts for `opus`, `sonnet` and `haiku`; Codex is deferred to a later change.
- [ ] M0.4 Create a two-task Orca run with `--deps` and one decision gate by hand; record the exact commands, the receipts and how a finished or lost worker is reported, because the adapter will parse these.
- [ ] M0.5 Check whether Orca or `claude -p --output-format json` exposes turns, tokens or cost per worker; if not, record that the run record holds wall time and retry counts only.

### Reuse spike

- [ ] M0.6 Read the current README and license of `open-factory`, the `zazencodes` factory, Bernstein, Microsoft Conductor and SWE-AF, and run each one's quickstart in a scratch repository; verify against five criteria: runs the `claude` CLI on a subscription, works beside Orca, supports a per-stage model, supports an escalate outcome, has recent maintenance.
- [ ] M0.7 Write `docs/reuse-decisions.md` with a copy, reimplement or skip decision per candidate and the evidence; verify no file is copied without a license read from its source repository and a NOTICE entry.
- [ ] M0.8 List which installed skills each stage will delegate to (OpenSpec, superpowers, mattpocock, gstack, `icm-architect`) and check each skill's current text; verify no stage prompt copies skill text.
- [ ] M0.9 Scaffold a sample factory workspace with `icm-architect` for the six stages and run its `links.py`; verify every contract input resolves and one stage's loaded context stays under about 8,000 tokens.

### First increment by hand

- [ ] M0.10 Pick one small real feature in one project and run it as the walking-skeleton increment with the installed skills and no factory code: a one-paragraph roadmap, a short interview, one OpenSpec change, a confidence check, two or three tickets, tests first, a gate, a review and a demo.
- [ ] M0.11 For every step write down where a claim was made without evidence and what evidence would have caught it; verify the list becomes the first set of gate checks.
- [ ] M0.12 Hold a short retro with the owner after the demo and record what the plan got wrong; verify the notes feed the next increment's plan.

### Reuse decision rule

- [ ] M0.13 Write `docs/reuse-decisions.md` with a copy, reimplement or skip decision per candidate, with the license read from its source repository, the five criteria and the evidence; verify no file is copied without a license and a `NOTICE` entry.

### Plugin spikes

- [ ] M0.14 In a scratch repository commit `extraKnownMarketplaces` and `enabledPlugins` for a local test marketplace, open it as a second user would, and record exactly what appears and which command is still needed; verify against the docs.
- [ ] M0.15 Check that `bin/factory` is on the PATH inside a subagent and a `claude --bg` session, and that `${CLAUDE_PLUGIN_ROOT}` resolves in a skill body.
- [ ] M0.16 Write a `TaskCompleted` and a `SubagentStop` hook that run a failing test; verify both block a false "done", and record which exit or JSON form works.
- [ ] M0.17 Run one small ticket three ways (subagent, `claude --bg`, Orca worker); record wall time, rate-limit use, visibility and failure reporting, and choose the default runner.
- [ ] M0.18 Run a worker in `auto` or `acceptEdits` with an allowlist and confirm it can finish a ticket without bypass mode; record what needed an allow rule.
- [ ] M0.19 Run `claude plugin eval` on a stub plugin with one skill-trigger case; record the cost, the JSON shape and the exit codes.
