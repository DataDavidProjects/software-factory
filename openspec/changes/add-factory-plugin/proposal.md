## Why

Milestone 1a of the software factory (`docs/vision.md`). The factory must be installable into existing repositories and improve on its own release line before any stage exists. The owner wants one factory, improved over time, used across many repositories.

## What Changes

- Add the factory as a Claude Code plugin in its own public marketplace repository, with one skill and a `factory` command that print and check its version.
- Add `factory init`, `factory doctor` and `factory upgrade`, a version pin and schema version per project, rollback by moving the pin, and the committed marketplace registration for teammates.
- Add a release pipeline: plugin validation in strict mode, type check, lint, tests, OpenSpec validation, behavior evals above a threshold with a cost cap, a version-drift audit and a public-repository hygiene check, then tag and changelog.

## Capabilities

### New Capabilities

- `factory-distribution`: versioned plugin install, teammate registration, pin, upgrade, rollback, compatibility, release pipeline, public-repository hygiene.

### Modified Capabilities

None.

## Impact

- Public repository `software-factory` under the owner's account, Apache-2.0; Python 3.12 run through `uv`; strict typing; prompts in YAML.
- Depends on the `claude` and `openspec` CLIs and on `uv`.
- Adds `factory.yaml`, `.factory/` and marketplace entries in `.claude/settings.json` to adopting projects.
- Nothing private may enter the repository; the hygiene check enforces it.
