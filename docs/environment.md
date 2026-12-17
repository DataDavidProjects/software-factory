# Environment (checked 2026-12-15)

## M0.1 Installed versions

| Tool | Version | Note |
|---|---|---|
| orca | 1.4.310 | app running, runtime ready |
| openspec | 1.12.0 | `validate --all --strict` passes |
| claude | 2.1.346 | logged in with `claude.ai`, provider `firstParty`, plan `pro` |
| uv | 0.9.17 | provides Python 3.13 |
| python3 (system) | 3.10.16 | below the 3.12 convention; run the factory through `uv`, never the system Python |
| git | 2.50.1 | |
| node | 24.12.0 | |

## M0.2 Subscription evidence (partial)

- `claude auth status`: `authMethod: claude.ai`, `apiProvider: firstParty`, `subscriptionType: pro`.
- `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` are not set in the shell.
- `orca account list`: one managed Claude account, the claude.ai login, marked active.
- Throwaway worker run (dispatch `ctx_e365b9face33`, `claude-haiku-5-5`, effort `low`): it started under the active claude.ai account, created `hello.txt` and ended `succeeded`. No API key variable was set.
- Still open: Orca and the CLI expose no usage or cost readout, so consumption of subscription limits (not API credit) is confirmed only indirectly. Check the claude.ai usage page and the Anthropic Console for API charges once.

## M0.3 Models and efforts Orca accepts for Claude

Source: `orca agent models --agent claude --json`.

| Alias | Model id | Efforts |
|---|---|---|
| opus | `claude-opus-5-5` | low, medium, high, xhigh, max |
| sonnet | `claude-sonnet-5-5` | low, medium, high, xhigh, max |
| haiku | `claude-haiku-5-5` | low, medium, high, xhigh, max |

Bare aliases `opus`, `sonnet` and `haiku` are also accepted. `claude-haiku-4-5-20251001` takes no effort level.

Orca is an optional adapter. Everything from here to the end of the Orca sections describes it only; the baseline runner is still to be proven (M0.20).

## M0.4 Commands the optional Orca adapter will wrap

`orca orchestration`: `run-create`, `task-create`, `worker-start` (`--spec`/`--task`, `--agent`, `--model`, `--effort`, `--worktree new-child`, `--deps`, `--retry-of`, `--keep-open`, `--json`), `worker-show`, `worker-read`, `worker-stop`, `gate-create`, `gate-resolve`, `ask`, `reply`. Recorded from the throwaway run:

```
orca repo add --path <git repo> --json
orca orchestration run-create --objective <text> --json            -> {runId}
orca orchestration worker-start --spec <text> --agent claude --model claude-haiku-5-5 \
    --effort low --worktree new-child --repo path:<repo> --name <n> --task-title <t> --json
    -> {dispatchId, taskId, runId, state: "ready", workspace, terminal, keptOpen}
orca orchestration worker-show --dispatch <id> --json
    -> {state: "succeeded", stage: "settled", settings.runtime.model/effort, liveness, terminalState}
orca orchestration worker-read --dispatch <id>                     -> transcript text
```

- The worker reports completion itself with a `worker_done` message carrying `outcome`, `filesModified`, `taskId` and `dispatchId`; the coordinator is woken by it, so the adapter reads that message and confirms with `worker-show`.
- Settings are echoed back (`configured` and `runtime`), so the adapter can verify the model and effort it asked for.
- Not exposed: tokens, turns or cost. The run record holds wall time and retry counts only (M0.5).
- A worker started in a new worktree stays open (`keptOpen: true`) until released.
### Task graph and decision gate (run `run_7a0e2f9a307e`, two Haiku workers)

```
orca orchestration task-create --run <run> --task-title <t> --spec <text> [--deps '["<taskId>"]'] --json
    -> {taskId}; status "ready" without deps, "pending" with unmet deps
orca orchestration task-list --run <run> [--ready] --json     -> tasks[{id, status, title, deps}]
orca orchestration worker-start --task <taskId> ...           (same flags as --spec)
orca orchestration gate-create --task <taskId> --question <text> --options '["yes","no"]' --json
    -> {gateId, status: "pending"}; the task becomes "blocked"
orca orchestration gate-resolve --id <gateId> --resolution <text> --json
    -> {status: "resolved"}; the task returns to "ready"
```

| Check | Observed |
|---|---|
| B declared `--deps [A]` | B is `pending`; only A is in `--ready` |
| Start B before A is done | refused: `task_not_startable`, `unmetDependencies: [A]` |
| A finishes | A `completed`, B flips to `ready` with no action from the coordinator |
| `gate-create` on B | B becomes `blocked`; `worker-start` is refused with `task_not_startable` |
| `gate-resolve` | B `ready` again; the worker then ran and B ended `completed` |

- Each task got its own worktree and branch (`m0-a`, `m0-b`); each held only its own file, so workers do not share files.
- A worktree branches from the base ref, so B did not see A's `a.txt`. A dependent ticket that needs A's code must branch from A's branch, or A must be merged first. The adapter must handle this (`--base-branch`).
- Refusals return `ok: false` with a typed `error.code`, so the adapter can parse them.
### Failed, stopped and abandoned workers (run `run_b762d005d08b`, three Haiku workers)

| Case | Command | Dispatch state | Task status | Process |
|---|---|---|---|---|
| Worker reports failure | worker sends `worker_done --outcome failed` | `failed`, stage `settled` | `failed` | still `live` and idle until released |
| Coordinator stops a worker | `worker-stop --dispatch <id>` | `stopped`, stage `process_stopped` | `blocked` | `liveness: exited`, terminal closed |
| Coordinator abandons a worker | `worker-abandon --dispatch <id>` | `abandoned` | `blocked` | **still `live`**: "no process was stopped or deleted" |

- A stop is not a failure: the task goes to `blocked`, not `failed`, so the adapter must map `stopped` and `abandoned` to a lost worker, never to passed.
- **Abandon leaves a live process** that keeps spending subscription limits. `worker-stop` afterwards does nothing (`alreadySettled`), `worker-release` is refused (`identity_unproven`) and `terminal close` is unsupported for a chat worker. Only removing the worktree ended it. The adapter must use `worker-stop` for a stuck worker and never `worker-abandon` (spec: `factory-runner`, task 4.5a).
- `worker-show` reports `liveness` (`live` or `exited`) and `activity` (for example "waiting on its background task ..."), so a stall guard can read it.
- **Retry:** `worker-start --task <taskId> --retry-of <dispatchId> ...` works for a `failed` and a `blocked` (stopped) task and reuses the same worktree. `--retry-of` alone is refused (`Missing --task or --spec`).
- A failed worker is still `live` after it reports; the adapter must release it, or live workers accumulate.

## Findings that change the design

- **Plan is `pro`.** Its rate-limit window is the tightest case, so default `max_parallel_workers` should start at 1 or 2 until measured.
- **System Python is 3.10.** The package targets 3.12 and must be invoked through `uv`.

## M0.20 Baseline runner proof (subagents, no Orca)

Scratch repo, one coordinator `claude -p --model sonnet --effort low --permission-mode acceptEdits`, agents defined as `.claude/agents/*.md` with `model: haiku`. Same claude.ai login, no API key.

| Contract item | Result | How |
|---|---|---|
| One worktree per ticket | works | agent frontmatter `isolation: worktree` gives each subagent its own worktree under `.claude/worktrees/agent-<id>` and its own branch `worktree-agent-<id>`; the subagent commits there |
| Dependency: B starts from A's work | works, manually | `isolation: worktree` branches from `HEAD`, so the coordinator creates the worktree itself (`git worktree add .factory/wt-b -b ticket-b <A branch>`) and uses an agent without isolation told to work in that directory; B saw `a.txt`, and `git log` showed B's commit on top of A's |
| Hook blocks a false "done" | works | `SubagentStop` hook (matcher = agent type) ran in the subagent's worktree and returned `{"decision":"block","reason":...}`; the subagent continued, created the missing file and finished; the hook ran twice (`stop_hook_active` false, then true) |
| Stop a running worker | works | `Agent` with `run_in_background: true`, then `TaskStop` with the agent id; result `Successfully stopped`, status `killed`, `subagent_stats.killed.parent = 1`, and no `sleep 300` process was left. Caveats: it was stopped right after launch, so a stop mid-work is untested; and one `sleep 300` process was still visible for a few seconds after the stop and then exited, so the factory must poll liveness until `exited` and not trust the stop reply alone |
| Failure and result reading | partial | the coordinator gets the subagent's final text; `--output-format json` adds `subagent_stats` (spawned, completed, failed, killed, refused) and per-model `modelUsage` |
| Decision gate | factory-held | no native gate; the coordinator held it in its own logic. The factory must store the gate in the run record |

Hook payload fields available to the gate script: `cwd` (the subagent's worktree), `agent_id`, `agent_type`, `last_assistant_message`, `agent_transcript_path`, `stop_hook_active`, `permission_mode`, `model`.

### Findings

- **Tokens are available on the baseline (answers M0.5 for this runner).** `modelUsage` reports input, output and cache tokens per model, and `subagent_stats` reports counts. `total_cost_usd` is a list-price estimate (`costBasis: list`), not a charge; the run record may store tokens and treat the dollar figure as an estimate only.
- **`.claude/worktrees/` must be git-ignored.** `git add -A` in the scratch repo tried to add a subagent worktree as an embedded repository. `factory init` must add the path to `.gitignore`.
- **A subagent can obey a hook over its ticket.** The ticket said "do not create any file"; the block reason made the subagent create `DONE.txt`. So the block reason must come from the gate, and the gate itself must check real evidence, never a file the agent can write.
- **Worktrees are left behind.** Three worktrees stayed after the run; the factory must remove settled ones.
- **Cost of a run is small:** about 25 s and about 5 turns for a coordinator plus two Haiku subagents.
- **Not tested:** parallel subagents, a stop in the middle of real work, and a worker that crashes.

## Parallel subagents on a Pro plan (2026-12-15)

Scratch repo, coordinator `sonnet` low effort issuing all Agent calls in one message, each `builder` subagent (`haiku`, `isolation: worktree`) runs `sleep 20`, creates one file and commits. If the workers ran one after another, N workers would take about N x 20 s of sleep alone.

| Workers | Wall time | Sub-agents completed / failed / refused | Haiku output tokens | Haiku input incl. cache |
|---|---|---|---|---|
| 1 | 35 s | 1 / 0 / 0 | 631 | 14,002 |
| 2 | 36 s | 2 / 0 / 0 | 1,860 | 35,372 |
| 3 | 37 s | 3 / 0 / 0 | 2,003 | 54,544 |

- The workers ran in parallel: wall time stayed flat at about 36 s while the sleep time summed to 20, 40 and 60 s.
- No rate-limit or usage-limit error, no `concurrency_limit` refusal, no retries. Each worker had its own worktree and branch, and every commit landed.
- Haiku tokens grow about linearly with workers (about 14 k input and about 0.6 k to 2 k output tokens each for this tiny task). The Sonnet coordinator stayed near 45 k cached input and under 1 k output tokens.
- Limits of this test: tiny tasks, three workers, one short window. A real ticket reads files, runs tests and retries, so it will use far more tokens per worker, and the Pro window is shared with your own Claude sessions. Parallelism is proven; the safe count for real work is not.
- Decision: keep `max_parallel_workers` at 2 by default for Pro until the first real ticket shows its token use, and let a project raise it.

## Plugin mechanics (M0.14 to M0.16, 2026-12-15)

Scratch plugin `factory-test` (one skill, one agent, `bin/factory`, hooks) in a local marketplace; `claude plugin validate` run on both. Headless runs used `claude -p` with `--permission-mode acceptEdits`.

| Task | Result |
|---|---|
| M0.14 Commit `extraKnownMarketplaces` and `enabledPlugins`, open as a second user | **Not enough on its own in headless mode.** With only the committed project settings, the plugin did not load: no `factory` command and no `factory-test` skill. After `claude plugin marketplace add <source> --scope project` and `claude plugin install <plugin>@<marketplace> --scope project`, the plugin loaded, `factory` was on the PATH and the skill was listed. The interactive trust prompt (which may install from the settings alone) is untested. `docs` must say: two commands are needed in headless and CI use |
| M0.15 `bin/factory` on the PATH inside a subagent | **Works** in the main session and inside a plugin subagent (`command -v factory` gave the plugin's `bin/factory`); the script ran with the project as its working directory |
| M0.15 `${CLAUDE_PLUGIN_ROOT}` in a skill body | **Resolves** to the plugin directory when written in the skill text |
| M0.16 `SubagentStop` plugin hook blocks a false "done" | **Works**: `{"decision":"block","reason":...}` on stdout, exit 0; the subagent continued and created the missing file; the hook ran twice, as before |
| M0.16 `TaskCompleted` plugin hook blocks | **Works**: exit code 2 plus a message on stderr; `TaskUpdate` returned "TaskCompleted hook feedback: ... blocked", and the task stayed `pending`. Payload includes `task_id`, `cwd`, `session_id`, `hook_event_name` |

### Findings

- **`CLAUDE_PLUGIN_ROOT` is not set inside `bin/` scripts** (the script saw `unset`). It resolves in skill text and in the `command` of a hook entry, but a `bin/` script must find its own directory from `$0`.
- **`bin/` is refused by claude.ai.** `claude plugin validate` warns that Claude Code loads plugins with files in `bin/`, but claude.ai does not. So the factory works in Claude Code only, which matches the scope, and the warning should be noted in the plugin docs.
- **Quote the root in hook commands:** `"\"${CLAUDE_PLUGIN_ROOT}/hooks/gate.sh\""`; validate warns about paths with spaces otherwise.
- **Plugin hooks apply to every session with the plugin enabled**, including headless ones, and a failing `TaskCompleted` hook blocks the model until it supplies evidence; the gate must therefore explain exactly what evidence it wants.
- **Installing touches user-level state**: the install put a copy in the plugin cache and registered the marketplace; both were removed afterwards (`plugin uninstall`, `marketplace remove`, and the cache directory by hand, because `marketplace remove` left it).
- **Not tested:** the interactive trust prompt, version pinning and upgrade of an installed plugin, `claude plugin eval` (M0.19), and a plugin hook with the agent running under `auto` mode (M0.18).

## M0.10: one real feature by hand (`factory gate`)

Feature: a CLI that runs configured checks, prints a table, writes a JSON report and exits 0, 1 or 2. Built in a scratch repo (`/private/tmp/factory-m0-10`, not kept) with `claude -p` workers, one git worktree per ticket, no factory code. Plan, tickets and a validated OpenSpec change were written first; tests were written before the code and seen failing.

| Step | Model | Wall time | Output tokens | Result |
|---|---|---|---|---|
| T1 tests | Sonnet | 26 s | 3,865 | red as expected |
| T1 build | Haiku | 26 s | 3,938 | 31 tests, ruff, mypy pass first run |
| T2 tests | Sonnet | 32 s | 3,418 | red |
| T2 build | Haiku | 37 s | 6,701 | 51 tests pass first run |
| T3 tests | Sonnet | 32 s | 5,229 | red |
| T3 build | Haiku | 41 s | 6,345 | 70 tests pass first run |
| Review | Opus | 34 s | 2,265 | 6 findings |

Findings:
- **Haiku pass rate: 3 of 3 tickets on the first attempt**, when the tests exist first and the gate (pytest, ruff, mypy strict) is in the prompt. No escalation was needed. Sample is tiny and the tickets were small.
- **Cost shape:** each worker read about 130k to 185k cached tokens (CLI context plus project) and wrote 4k to 7k tokens. Cache reads dominate, so per-ticket cost is set by context size, not by code written. Total for the feature: about 28k output tokens across 7 calls, roughly 4 minutes of worker time. Real quota use still needs the claude.ai usage page (M0.2).
- **`claude -p` reports a Haiku line on every call** (about 1.3k input tokens), even for Sonnet and Opus runs, so per-model sums must not double count it.
- **Permissions:** `--permission-mode acceptEdits` with an allowlist of `uv run`, `git status` and `git diff` ran unattended in every worker. This answers M0.18 for the baseline.
- **A dependent ticket** needed the rebase onto its dependency's branch before its tests could import the dependency. Parallel starts of T1 and T2 were unsafe because T2's tests import T1's model.
- **The independent review earned its cost.** Opus found real defects the gate passed: an uncaught `UnicodeDecodeError` in config loading, a table column that runs together on long names, an unhandled error writing the JSON report, two untested `ValueError` paths, no test that the process exit code equals `main()`'s return, and inline `if` use against the style rule.

### M0.11: claims made without evidence, and the check that would have caught each

| Where | Claim | Evidence that was missing | Gate check |
|---|---|---|---|
| Test writers | "tests cover the ticket" | no coverage or mutation measure; the review found 3 untested paths | coverage threshold on new files; mutation or seeded-bug check |
| Builders | "all pass" | none missing: pytest, ruff, mypy were run by the factory, not trusted | keep: gate runs the checks itself |
| Builders | style rules followed | style was not checked mechanically; 5 inline-`if` lines slipped through | a style check in the gate (lint rule or script) |
| Plan | "confidence: high" | no check that error paths were listed | a ticket must list its error paths and each needs a test |
| Whole feature | "exit code is the contract" | no test ran the installed `factory` process | an end-to-end test through the real entry point |

Retro (M0.12) is for the owner after reading this section.

## M0.19: `claude plugin eval` on a stub plugin

Stub plugin with one skill that returns a secret phrase, one case (`evals/smoke/prompt.md` plus graders), run with `--no-publish --trust-plugin`.

| Check | Result |
|---|---|
| Case layout | `evals/<case>/prompt.md` (front matter: `max_turns`, `allowed_tools`) and `graders/*.md` (front matter: `type`, `weight`, plus type fields). `claude plugin eval init --bare <name>` scaffolds it |
| Grader types | `regex`, `tool_order`, `tool_used`, `file_exists`, `llm`, `baseline`. An unknown type fails loading with the valid list |
| Passing run | exit 0; with-and-without arms: score 1 with the plugin, 0 without, `delta: 1`. Wall time 16 s, `costUsd` 0.17 (list-price estimate, not billed) |
| Failing run | exit 1 when a case scores below `--threshold` (default 1.0) |
| Cost cap | `--max-cost-usd` is checked before each run, so one run can overshoot; exit stayed 1 from the threshold, and `partial` was false with a single run |
| JSON shape | `schemaVersion`, `claudeVersion`, `durationSeconds`, `costUsd`, `partial`, `suite`, `cases[].arms.{with,without}[]` (score, passed, turns, costUsd, judgeCostUsd), `cases[].aggregates`, `aggregates` (casesTotal, casesPassed, overallScore, overallPassRate, meanDelta) |
| Subscription | ran on the claude.ai login with no API key set; the default LLM grader is Haiku |

Findings:
- **Publishing is on by default** when the account supports it: the HTML report is sent to claude.ai. Always pass `--no-publish` (private repos, CI), and say so in the release docs.
- **The default is a with-without run**, so every case runs twice; `tool_used: Skill` then counts as an indicator, not a score. Use `--ablation none` to halve the cost.
- **`--runs` did not change `runsPerCase`** (still 3 in the JSON) though the run count dropped; read per-arm entries, not that field.
- **Fits the release gate** of `add-factory-plugin`: exit code 1 below threshold, JSON for the report, a cost ceiling. The factory's own stage evals (`add-factory-evals`) stay separate: this tool checks that skills trigger and answer, not that a stage passes tickets.

## M1 checks (tasks 1.1 to 1.8)

- A scratch repository ran `factory init`, was committed and cloned; in the clone the committed settings alone did not install the plugin, but the project start-up hook printed the install command once. After `marketplace add` and `install` in the clone, `factory doctor` reported every check ok.
- `claude plugin eval` on the factory plugin: two cases, three runs each, score 1.0, about 0.37 USD list-price estimate per run of the suite. A first draft used a regex grader that was too specific for a free-text answer and failed at random; graders for model text must test something the answer must contain.
- `engines` in `plugin.json` passes `claude plugin validate --strict`.

## Task 1.6 dry run against a local bare repository

Local bare repo `remote.git`, tags `factory--v0.1.0` and `factory--v0.1.1` pushed to it (the real `origin` was never touched), two scratch projects, all removed afterwards.

| Step | Result |
|---|---|
| Release 0.1.0 and 0.1.1 | `release.cli tag` ran every check including evals, then created the tag locally |
| Install into two scratch repos | `factory init`, `marketplace add`, `plugin install`; `factory doctor` reported every check ok |
| Move the pin to `>=0.1.1,<0.2.0`, run `factory upgrade` | the plan was shown; declining left `factory.yaml` byte for byte unchanged; `--yes` and a typed `y` applied schema 1 to 2 |
| Roll back: plugin 0.1.0, pin `>=0.1.0,<0.1.1` | `check` stopped with both versions while the pin was wrong, and passed once the pin was moved back |

Findings:
- **`marketplace add` rejects `file://` and `git+file://` URLs** ("Invalid marketplace source format"). Only `owner/repo`, `https://...` and paths are accepted, so the dry run used a clone of the bare repo checked out at the tag as a directory marketplace. A directory marketplace is read in place, so both projects saw the same version; per-project version pinning through a git `ref` is not verified until a real remote exists.
- **The first headless session after `plugin install` did not have `factory` on its PATH**; the next session did. Retest on a real install before relying on a same-session first run.
- **A project hook cannot see the plugin `bin/` on PATH**, so `command -v factory` printed the install reminder even when installed. The reminder now asks `claude plugin list --json` (about 1 s) and is silent when the plugin is installed for this project or for the user.
- **Rolling back to 0.1.0 cannot report a newer project schema**, because that release predates the check; the check exists from 0.1.1 on.

## Milestone 2 build notes (`add-factory-core`)

- **Baseline adapter is a headless `claude -p` session per ticket**, not an in-session subagent: the Python engine cannot call the Agent tool. `--max-turns` is accepted by `claude -p` but is missing from `claude --help`, so it is an undocumented flag to re-check on upgrade.
- **Pro 5-hour limit reached during the first real trial** (about 25 hours of M0 and M1 work earlier the same day). A worker then exits at once with `is_error: true`, `api_error: usage_limit_reached`, `api_error_status: 429` and a result text naming the reset time. The first engine version counted that as a lost worker, retried twice and escalated the ticket. It now recognises the rate limit, records a `subscription_usage` limit event, pauses the run without a retry or escalation, and resumes on a person's decision.
- **Engine tests ran on two runners**: a scripted fake and the real `claude` adapter pointed at a fake `claude` script, which covers process start, stop, liveness and log parsing without spending quota.
- **Bugs the tests found**: the owned-files diff compared a dependent ticket against `main` instead of its dependency branch, so every upstream file looked stray; and the circuit breaker overwrote the escalated status of the ticket that tripped it.
- **Not yet measured**: token use per ticket and Haiku's pass rate on real tickets (task 9.1) wait for the usage window to reset.

## Milestone 2 real trial (task 9.1), 2026-12-17

Scratch repo, change `add-slug`, two tickets (T-002 depends on T-001), real Haiku workers over `claude -p`, no Orca. Plan and tickets were written by hand; the plan check, ticket check, run, gate and merge approval were the real engine.

| Item | Result |
|---|---|
| Haiku pass rate | 2 of 2 tickets passed the gate on the first dispatch, 0 retries, 0 escalations |
| T-001 | 13 turns, 39 s, 16 input, 3,935 output, 11,137 cache-write, 337,408 cache-read tokens, 0.008 USD notional |
| T-002 | 15 turns, 56 s, 18 input, 3,881 output, 34,214 cache-write, 355,864 cache-read tokens, 0.013 USD notional |
| Merge | `approve-merge` marks a ticket approved; nothing merges, a person merges |

The USD figure is the notional API price from the log. The subscription does not bill it.

**Finding.** The first run failed on a false stray-file alarm. The worker was right and `make check` passed. The gate counted the worker's own `check.md` and `result.md`, `__pycache__` and `uv.lock` as files outside the ticket. The engine retried, escalated to Sonnet and stopped on the repeat-failure guard. Fix: the gate now ignores the ticket's own run folder and the `gates.ignore_paths` globs from the config. A test covers it.

**Not covered by the trial.** Plan and tickets stages as model-driven skills, the interactive plugin trust prompt, and `--allowedTools` as one joined argument beyond the commands the workers used.

## Eval libraries (add-factory-evals task 1.1), 2026-12-17

Pinned in the `evals` dependency group: `pydantic-evals 2.82.0`, `deepeval 4.3.7`. Both ran a stub judge with no API key set.

| Library | Custom judge | Result |
|---|---|---|
| DeepEval | subclass `DeepEvalBaseLLM` with `load_model`, `generate(prompt, schema=None)`, `a_generate`, `get_model_name`; pass it as `GEval(model=...)` with `async_mode=False` | `measure()` returned score 0.8. DeepEval calls `generate` with a pydantic `schema` (`Steps`, then `ReasonScore`) and expects an instance of it back. |
| pydantic-evals | subclass `Evaluator` (dataclass) with `evaluate(ctx)` returning bool, number or string; `Dataset(name=..., cases=[...], evaluators=[...]).evaluate_sync(task, progress=False)` | `report.cases[i].assertions` holds the results. `Dataset` needs a `name`. |

- `GEval(model=None)` falls back to an OpenAI model. The factory must always pass its own judge, and a test checks that.
- DeepEval 4.3.7 prints a `SyntaxWarning` from its own code on Python 3.14. It is harmless.
- The eval command imports both libraries lazily. A project that does not run evals does not need them.

## Milestone 2b eval trial (add-factory-evals tasks 5.1 and 5.2), 2026-12-17

Dataset `evals/cases` (8 cases: 4 tickets, 3 review with 2 seeded bugs, 1 build). Judge: Opus, medium effort. Deterministic checks use pydantic-evals; judged metrics use DeepEval `GEval` through the `claude -p` judge adapter. All calls ran on the Pro subscription.

| Run | Pass rate | Passed / failed | Subject tokens | Judge calls |
|---|---|---|---|---|
| Haiku, low | 75% | 6 / 2 | 249,709 | 12 |
| Sonnet, low | 75% | 6 / 2 | 236,604 | 12 |
| Haiku, degraded review prompt | 38% | 3 / 5 | 249,671 | 12 |

- **Tiers.** The pass rate is equal. Two cases flip in opposite directions (`build-clamp`: Haiku passed, Sonnet failed; `tickets-oversized`: the reverse). With 8 cases that is noise. Tokens are the sum of input, cache-creation and output tokens per call, and they are similar because each `claude -p` session carries about 25,000 tokens of fixed overhead. On this dataset Sonnet gives no measured gain over Haiku.
- **Both seeded bugs were found** by Haiku and by Sonnet (`recall 1/1`). The clean review case passed on both.
- **Regression visible (5.2).** Changing one line of the review prompt to "report only a problem that stops the code from running at all" flipped both seeded-bug cases from pass to fail. The comparison also showed one unrelated flip (`tickets-small-clamp`), so single runs carry noise; repeat trials are needed before a gate decides on one flip.
- **Defaults taken from the first run.** A trivial `claude -p` call costs about 24,000 tokens. The first limits (30,000 per case, 400,000 per run) were too small, so the defaults are now 60,000 and 1,500,000.
- **Two eval bugs the first runs found.** The ticket prompt did not state the id format, so Haiku wrote `CLAMP-001`. The first subject run also read this repository's own files because it ran in the project directory; text calls now run in an empty scratch directory.
- **Not done.** Repeat trials (pass^k), Ragas, and a build subject run through the real worker runner.
