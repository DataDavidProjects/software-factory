# Milestone 0: prove it

Knowledge, not product. Not an OpenSpec change. Record results in `docs/`. Two tracks: the blocking track must finish before the change it unblocks is archived; the research track runs alongside and never blocks.

## Blocking track

Unblocks milestone 1 (install) and milestone 2 (walking skeleton).

### Runner and subscription (blocks milestone 2; the Orca tasks block milestone 3 only)

- [ ] M0.1 Record the installed versions of `openspec`, `claude`, Python and `uv` and `orca` in `docs/environment.md`; verify each command runs and note any missing one.
- [ ] M0.2 (optional Orca adapter) Run `orca account list`, confirm the selected account is the claude.ai login with no API key set, then start one throwaway Orca worker with `--agent claude --model <haiku id> --effort low` in a scratch worktree and confirm from the Anthropic Console or the CLI's own usage output whether it consumed subscription limits or API credit; record the evidence; if it bills an API key, fix the account selection or fall back to the subagent runner.
- [ ] M0.3 Record the Claude model ids and effort levels Orca accepts for `opus`, `sonnet` and `haiku`; Codex is deferred to a later change.
- [ ] M0.4 (optional Orca adapter) Create a two-task Orca run with `--deps` and one decision gate by hand; record the exact commands, the receipts and how a finished or lost worker is reported, because the adapter will parse these.
- [ ] M0.5 Check whether Orca or `claude -p --output-format json` exposes turns, tokens or cost per worker; if not, record that the run record holds wall time and retry counts only.

- [x] M0.20 (core proven, parallel and mid-work stop open) Prove the baseline with no Orca: from one Claude Code session, run a two-ticket graph with a dependency and a hand-held decision gate using subagents, each in its own git worktree, the second branched from the first; record how a subagent is stopped, how its result and failure are read, whether the worktree isolation option works, and whether a hook can block a false "done". This is the runner every user has, so it must pass before milestone 2 starts. Result (2026-12-15): isolation, dependency, hook block and stop all work; see `docs/environment.md`. Still open: parallel subagents on a Pro plan and a stop in the middle of real work.
- [ ] M0.21 Write the shared runner contract as a list of checks (dependencies, one worktree per ticket from the dependency's branch, limits, gates, stop, retry, release) and confirm the Orca receipts in `docs/environment.md` can satisfy each one; verify the same list is runnable against the baseline.

### Plugin mechanics (blocks milestone 1)

- [x] M0.14 (partial: headless needs two CLI commands; interactive prompt untested) In a scratch repository commit `extraKnownMarketplaces` and `enabledPlugins` for a local test marketplace, open it as a second user would, and record exactly what appears and which command is still needed; verify against the docs.
- [x] M0.15 Check that `bin/factory` is on the PATH inside a subagent and a `claude --bg` session, and that `${CLAUDE_PLUGIN_ROOT}` resolves in a skill body.
- [x] M0.16 Write a `TaskCompleted` and a `SubagentStop` hook that run a failing test; verify both block a false "done", and record which exit or JSON form works.
- [ ] M0.17 Run one small ticket three ways (subagent, `claude --bg`, Orca worker); record wall time, rate-limit use, visibility and failure reporting, and record when `runner.default: auto` should prefer each; the baseline stays the one that needs nothing else.
- [ ] M0.18 Run a worker in `auto` or `acceptEdits` with an allowlist and confirm it can finish a ticket without bypass mode; record what needed an allow rule. (baseline passed in M0.10: acceptEdits plus an allowlist ran unattended; the plugin hooks case is untested)
- [ ] M0.19 Run `claude plugin eval` on a stub plugin with one skill-trigger case; record the cost, the JSON shape and the exit codes.

## Research track

Informs stages and reuse decisions; does not block the install or the skeleton.

### Reuse spike

- [ ] M0.6 Read the current README and license of `open-factory`, the `zazencodes` factory, Bernstein, Microsoft Conductor and SWE-AF, and run each one's quickstart in a scratch repository; verify against five criteria: runs the `claude` CLI on a subscription, works beside Orca, supports a per-stage model, supports an escalate outcome, has recent maintenance.
- [ ] M0.7 Write `docs/reuse-decisions.md` with a copy, reimplement or skip decision per candidate and the evidence; verify no file is copied without a license read from its source repository and a NOTICE entry.
- [ ] M0.8 List which installed skills each stage will delegate to (OpenSpec, superpowers, mattpocock, gstack, `icm-architect`) and check each skill's current text; verify no stage prompt copies skill text.
- [ ] M0.9 Scaffold a sample factory workspace with `icm-architect` for the six stages and run its `links.py`; verify every contract input resolves and one stage's loaded context stays under about 8,000 tokens.

The M0.7 decisions follow the rule in `docs/reuse-map.md`: no file is copied without a license read from its source repository and a `NOTICE` entry (this replaces the former duplicate task M0.13).

### First increment by hand

- [x] M0.10 Pick one small real feature in one project and run it as the walking-skeleton increment with the installed skills and no factory code: a one-paragraph roadmap, a short interview, one OpenSpec change, a confidence check, two or three tickets, tests first, a gate, a review and a demo.
- [x] M0.11 For every step write down where a claim was made without evidence and what evidence would have caught it; verify the list becomes the first set of gate checks.
- [ ] M0.12 Hold a short retro with the owner after the demo and record what the plan got wrong; verify the notes feed the next increment's plan.
