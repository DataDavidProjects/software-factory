# Proposal

## Why

In the first real project, the roles ran 35 times in about two and a half hours. The user then asked for speed and made about 60 commits with no factory. The ticket and the tasks stayed old. The factory had no light mode and no way to catch up.

## What Changes

- A Live route: the lead makes small, visible changes directly. No ticket, no roles and no gates.
- `factory drift` lists the code commits since the last sync.
- A syncer role and a sync skill bring the tickets and specs up to date. The user approves once.
- The plan and slice skills check the drift before deep work.
- One story is one slice.
- A router, given at each session start, picks the route for each request. Risk comes before size.
- `factory drift` marks files with a risky name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `factory-planning`: the Live route, the router and the sync.
- `factory-team`: the syncer role.

## Impact

- New `drift.py`, `router.md`, `live` and `sync` skills and `syncer.md`. Changes in `cli.py`, `roles.json`, the plan and slice skills, `README.md` and `docs/process.md`.
