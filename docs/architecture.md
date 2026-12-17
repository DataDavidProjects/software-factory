# Architecture

How the factory is built and what it reuses.

## Architecture in one picture

```
public repo = marketplace + plugin            each project
  skills   one thin skill per stage    ->      .claude/settings.json   marketplace entry
  agents   role + model in frontmatter         factory.yaml            version pin, config
  hooks    block "done" without evidence       .factory/<change>/      run state as files
  bin/factory  deterministic commands
  prompts, templates, migrations        runner port: claude -p workers | Orca | claude --bg
```

Skills steer, scripts enforce, hooks block. An agent never decides alone that a ticket passed. Every cap and guard is configuration; a run that hits one pauses or escalates, never loops silently, and `factory status` shows it live from the run record.

## What exists and what we reuse

| Need | Use |
|---|---|
| Workers, models, DAG, worktrees, gates | the runner port: headless `claude -p` workers, one per ticket in its own worktree (the adapter in milestone 2, needs only `claude`; the factory supplies the graph, gates and worktrees). Orca and `claude --bg` are optional adapters added in milestone 3 and picked by `auto`; every adapter passes one contract suite |
| Specs | OpenSpec |
| Interview, TDD, review, QA, verification | installed skills: superpowers, mattpocock, gstack, `openspec-*` |
| Small context per worker | `icm-architect` |
| Release practice | reimplemented from `superpowers` (MIT): one version file, bump script, drift audit, structure tests, separate evals |
| Whole-pipeline references | `open-factory` (MIT reported; ideas: holdout scenarios, fix-round cap, circuit breaker) and `zazencodes` (GPL-3.0 reported; ideas only). Neither enforces gates in code; we do |
| Concepts only | Claude Managed Agents (API-billed, so not a runtime): agent / environment / session split, versioned agent config, rubric plus separate grader with a hard iteration cap, per-run budget cap that pauses, typed events |
| Patterns | SWE-AF (role map, FIX/APPROVE/BLOCK), Bernstein, Microsoft Conductor |
