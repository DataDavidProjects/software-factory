# Install, pin, upgrade, roll back

The factory is a Claude Code plugin. It works in Claude Code only (the plugin has a `bin/` folder, which claude.ai refuses). It needs `claude` 2.1.275 or later, and `uv`.

## Install into a repository

```bash
factory init --source <owner/repo | git url | local path>   # run once, in the repository
claude plugin marketplace add <same source> --scope project
claude plugin install factory@factory-market --scope project
factory doctor
```

`factory init` adds only `factory.yaml`, `.factory/`, one line in `AGENTS.md` and the marketplace entries plus a start-up reminder in `.claude/settings.json`. It changes nothing else, and running it twice changes nothing.

## A teammate opens the project

Committed settings register the marketplace after the folder is trusted, but the plugin still needs the two commands above once per clone. Until then the session prints the install command (checked: headless runs, one reminder, plugin absent). Fully automatic install needs managed settings and is not required.

## Pin

`factory.yaml` holds the accepted range:

```yaml
schema_version: 1
factory:
  accepted_versions: ">=0.1.0,<0.2.0"
```

`factory check` and `factory upgrade` stop and name both versions when the installed plugin is outside the range. `factory doctor` reports the same without stopping.

## Upgrade

1. Update the plugin: `claude plugin update factory@factory-market`.
2. Widen `accepted_versions` in `factory.yaml` when you accept the new release.
3. Run `factory upgrade` (no migrations exist in 0.1.x; it reports that nothing is needed).
4. Run `factory doctor`.

## Roll back

Move the pin back: set `accepted_versions` to the earlier range and install that tag (`claude plugin install factory@factory-market --scope project` after pointing the marketplace at the earlier tag). `factory doctor` reports any schema difference.

## Release (maintainers)

```bash
uv run python -m release.cli check              # code checks, no model calls
uv run python -m release.cli check --with-evals # plus behavior evals on the subscription
uv run python -m release.cli bump 0.1.1         # sets version fields and writes the changelog section
uv run python -m release.cli tag                # all checks including evals, then a local tag factory--vX.Y.Z
```

- CI runs the code checks only: evals need a claude.ai login, never an API key.
- `claude plugin eval` publishes its HTML report to claude.ai by default; the release tooling always passes `--no-publish`.
- The hygiene check fails on any home path, email address, token pattern or run record in a tracked file.
- Tags are created locally and never pushed by the tooling.
