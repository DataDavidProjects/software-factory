## 1. Plugin shell


- [x] 1.1 Create the repository as marketplace plus plugin (`.claude-plugin/marketplace.json`, `plugins/factory/.claude-plugin/plugin.json` at 0.1.0 with `engines`), one skill and a `bin/factory` that prints its version through `uv run --script`; verify `claude plugin validate --strict` passes and the command runs from a scratch repository.
- [x] 1.2 Add `factory init`, `factory doctor` and a no-op `factory upgrade`; verify in a scratch copy of an existing repository that only `factory.yaml`, `.factory/`, one `AGENTS.md` line and the `.claude/settings.json` marketplace entries are added.
- [x] 1.3 Add the version pin and schema version to `factory.yaml`, the `SessionStart` schema reminder and the compatibility check; verify an out-of-range plugin stops a command.
- [x] 1.4 Add the release pipeline as a local script and a CI workflow file: plugin validate, type check, lint, tests, OpenSpec validation, version-drift audit, hygiene check, then tag and changelog; verify a failing check blocks the tag and a seeded `/Users/<name>/` path fails the hygiene check.
- [x] 1.5 Add the first behavior eval suite with `claude plugin eval` (the factory skill triggers on a version question; it stays silent on an unrelated prompt, using `tool_used` with `min: 0, max: 0`; the plan skill gets its own case when it exists in milestone 2) with a threshold and cost cap; verify the exit code gates the release.
- [ ] 1.6 After the owner approves creating the public repository, push and release 0.1.0, install it into two scratch repositories, release 0.1.1, move each pin and run `factory upgrade`; verify the migration is shown, confirmed and applied, declining changes nothing, and moving the pin back rolls back.
- [x] 1.7 In a second scratch clone, verify what a teammate sees with only the committed settings (marketplace registered, plugin install command reminded); record the result and keep the reminder path if auto-install is partial.
- [x] 1.8 Document installation, pinning, upgrading and rollback; no remote is created or pushed without the owner's approval.
