## Context

Milestone 1 of the software factory (see `docs/vision.md`). Before any stage exists, the factory must be installable into existing repositories as a versioned Claude Code plugin, upgradable on its own release line and checked by a release pipeline. This change builds only that shell: one skill and one command that prove install, pin, upgrade, rollback and release. Stages arrive in `add-factory-core` (1b).

Facts from the official Claude Code docs that shape it:

- A plugin bundles skills, agents (with a model each), hooks, scripts and a `bin/` that goes on the PATH.
- A marketplace repository serves plugins; a project pins a tag or commit; updates arrive only when the version changes.
- A committed marketplace registration is applied after the folder is trusted, but the plugin still needs one install command per clone unless managed settings are used.
- `claude plugin validate --strict` and `claude plugin eval` exist for structure and behavior checks.

## Goals / Non-Goals

**Goals:** install into any repository; version pin per project; deliberate upgrades with migrations; rollback by pin; a release pipeline that blocks on validation, tests, evals and hygiene; a public repository with no private data.

**Non-Goals:** any pipeline stage, worker or Orca code (change `add-factory-core`); managed settings or enterprise distribution; a hosted service.

## Decisions

### D1. The factory is a plugin
One repository is both the marketplace and the plugin. The plugin is the distribution unit; there is no separate tool install.

```
.claude-plugin/marketplace.json
plugins/factory/
  .claude-plugin/plugin.json     name, version, engines
  skills/        one thin skill per stage
  agents/        planner (opus), ticketer and tester (sonnet), builder (haiku), reviewer (opus)
  hooks/hooks.json               TaskCompleted and SubagentStop run the gate
  bin/factory                    deterministic commands: init, doctor, upgrade, check, gate
  prompts/ templates/ migrations/
```

| Part | Role | Why |
|---|---|---|
| Skills | steer a stage and call `factory` | stage know-how stays in installed skills |
| Agents | carry the model, tools and turn cap in frontmatter | one place to change a model |
| Hooks | block a "done" claim until `factory gate` passes | enforcement in code, not in a prompt |
| `bin/factory` | parse tickets, check the graph, run gates, write the run record | deterministic and unit-tested |

`bin/factory` is Python run through `uv run --script` with its dependencies declared inline, so no second install step exists. `factory doctor` reports a missing `uv`. Plugin-shipped agents ignore their own `hooks`, `permissionMode` and `mcpServers`, so hooks live at plugin level and permissions are set by the runner. Workers never run with `--bare`, which skips hooks.

`factory init` writes `factory.yaml` and `.factory/`, adds one pointer line to the project's `AGENTS.md`, and writes the marketplace registration into `.claude/settings.json`.

### D2. Distribution, versions and upgrades
| Layer | Lives in | Changes by |
|---|---|---|
| Factory code, prompts, skills, agents, hooks | the plugin | releases (tag `factory--vX.Y.Z`) |
| Project configuration | `factory.yaml` in each repo | the project's owners; carries a schema version and an accepted factory version range |
| Project state | `.factory/` in each repo | runs; migrated by `factory upgrade` |
| Cross-project lessons | `${CLAUDE_PLUGIN_DATA}` | the feedback loop; survives plugin updates |

- **Install for a teammate:** a committed `extraKnownMarketplaces` and `enabledPlugins` in `.claude/settings.json` registers the marketplace after the folder is trusted. The plugin itself still needs one `claude plugin install factory@<marketplace> --scope project` per clone, which `factory init` prints and the first-session hook reminds. Fully automatic install needs managed settings and is not required.
- **Versions:** `version` in `plugin.json` is the single source. A project pins a tag or commit `sha`. Updates reach a project only when it moves its pin.
- **Channels:** two marketplaces from the same repository, `stable` and `latest`. The owner's own projects follow `latest` to dogfood a change before it is promoted.
- **Rollback:** move the pin back to the previous `sha`. The docs name no rollback command, so this is verified in M0.
- **Migrations:** the docs name no migration hook. A `SessionStart` hook compares `schema_version` in `factory.yaml` with the plugin's schema and tells the person to run `factory upgrade`, which shows the diff, asks, applies versioned migrations and never touches project source.
- **Compatibility:** `engines` pins the minimum Claude Code version, and `factory doctor` reports a mismatch.
- **Link to the feedback loop:** in milestone 7 an approved improvement ships as a release, so the regression gate and the release pipeline are the same gate.

### D3. Release quality pipeline
| Layer | Tool | Blocks the release when |
|---|---|---|
| Structure | `claude plugin validate --strict` | any warning |
| Code | mypy strict, Ruff, pytest; hook scripts tested with JSON on stdin | any failure |
| Specs | `openspec validate --strict` on every change | any failure |
| Behavior | `claude plugin eval` with `--threshold`, `--max-cost-usd`, `--json` | score below threshold or partial run |
| Versions | one file lists every version field; a bump script and a drift audit; a test fails on drift | fields disagree |

Evals call real models, so each run has a cost cap. The docs show no hook grader, so hook behavior is tested through its effects on files. Releases are tagged; GitHub Releases hold the changelog; only the release tooling writes versions.

### D4. Security
Plugin hooks, scripts and MCP servers run outside the sandbox, so `bin/factory` stays small, reviewed and tested. Workers do not run in bypass mode by default: they run in `auto` or `acceptEdits` with an allowlist, one worktree per ticket and the owned-files check. M0 tests whether that is workable. The repository is public, so a check in the release pipeline fails on any absolute home path, email address or secret pattern, and no run data or project name is ever committed.

## Risks / Trade-offs

- **Version drift across projects:** pinned ranges and deliberate upgrades; `factory doctor` reports drift.
- **Public repository:** anything committed is published. Mitigation: the hygiene check in the release pipeline, and no remote is created or pushed without the owner's approval.
- **Repo auto-install is partial:** the plugin needs one install command per clone. Mitigation: `factory init` prints it and a session hook reminds; not a blocker.
- **Hooks run outside the sandbox:** mitigation: a small, tested `bin/factory`.
- **Evals cost money and are model-dependent:** mitigation: cost cap, threshold with a margin, and structure tests that cost nothing.

## Open Questions

- Whether `claude plugin eval` can test a skill that needs a repository fixture; recorded by the first eval (task 1.5).
- Whether repo-committed settings give a teammate any more than the marketplace registration; recorded by task 1.7.
