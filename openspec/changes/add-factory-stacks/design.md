## Context

The factory has stages, role profiles (model, effort, skills, context), a gate and evals. It has no notion of the technology a repository uses. The owner wants a factory that states the stack it follows, with one dev agent per stack that takes its best practices from a named source.

## Evidence from research

| Source | What it says | What we take |
|---|---|---|
| Dex Horthy, "12 Rules for a Software Factory That Doesn't Ship Slop" (AI Engineer talk, in the second brain `Raw/clippings`) | A factory is good engineering with agents building. Forward pressure starts work; back pressure (agent review, CI, lint) lifts quality. Unattended models do not maintain code; use lint rules against slop, plan before building, and keep the opinions you cannot buy. | Back pressure per stack is the main lever, so a stack carries gate commands and not only prose. |
| Cole Medin, "My AI Dark Factory Dream Is Dead" (clipping) | Plan the scope of one release, keep a person in the loop, and keep the issue as the input and the pull request as the output. | The factory stays human-gated. A stack never widens autonomy. |
| ZenML summary of a Factory AI talk (vendor, secondhand) | Specification, generation, verification, iteration. Context reaches agents through lint rules, `agents.md`, OpenAPI specs and decision records. Agents may be asked to improve the validation itself. | Practices live as files the worker can read, and lint rules are the preferred form. |
| Anthropic, "How we built our multi-agent research system" | Each sub-agent needs an objective, an output format, tool guidance and boundaries. Multi-agent runs cost far more tokens, and most coding work is not parallel. A later Anthropic guide warns that better prompting of one agent can match an elaborate system. | The stack agent has a written contract, and it must beat the generic agent in an eval before it is enabled. |
| Second brain: Five Parts of a Reliable Skill, Folders Instead of Agents, Skills Read Shared Context | A reliable skill has a job, toolbox, rules, check and feedback. Structure work as folders the model walks. Skills point to shared reference files instead of copying them. | The stack prompt has the five parts, the worker reads folders, and one knowledge root is shared. |
| Second brain: "You Can Learn Self-Improving AI Agents" clipping, Factory Self-Improvement Loop | Coding suits evals because there is a cheap score (a test passes or fails), mistakes are catchable and work repeats daily. A self-improvement is kept only if the score holds; weak graders get hacked. | Use the gate and run records as the score. A judge is opt-in and advisory. |
| Second brain: GroUSE note, Eval Rubric and Reviewer Agreement, Starting an Eval Suite | If a judge is used, test it first, version its rubric and run more than one trial. | Applies to the opt-in judged layer only. |

Warp's own factory page returned 404 when fetched, so Warp's design is cited only through the second brain note and is vendor-written. The Factory AI and Warp pieces are vendor content; the Slop Code Bench figure is the speaker's. No source found gives an empirical comparison of per-stack agents with one generic agent, so this change measures it.

## Goals / Non-Goals

**Goals:** a declared stack, a knowledge root as a parameter, a stack dev agent with a written contract, practices snapshotted per run, stack gates, and an enable rule based on real run records.
**Non-Goals:** a remote or git-URL knowledge source, writing new best-practice content, a stack reviewer (milestone 4), changing the second brain, automatic stack detection beyond file globs, any network fetch of practices, parallel specialists.

## Decisions

### S1: The knowledge root is a parameter
```yaml
knowledge:
  root: ""                       # path; empty means "not configured"
  env: FACTORY_KNOWLEDGE_ROOT    # environment variable that overrides the file
```
Resolution order: `--knowledge-root`, then the environment variable, then `knowledge.root`. A stack that names practices and finds no valid root stops the run with an error; the factory never falls back to nothing silently. Code holds no path to any second brain.

### S2: Practices are markdown folders behind a port
`PracticeSource.index(folder) -> tuple[PracticePage, ...]` and `read(page)`. The one adapter reads `*.md` files, takes `title`, `description` and `confidence` from optional front matter, and leaves `CONTEXT.md` and hub pages out of the page index while keeping the folder `CONTEXT.md` as the load rule. The second brain layout works unchanged, and so does any folder of notes. `min_confidence` (default `fact`) filters out pages whose front matter says `assumption` or `open`.

### S3: Components and stacks
A language is not a stack. A stack is a named combination of technologies that a kind of work uses together. The configuration has two levels.

```yaml
components:                         # reusable units, declared once
  python:    { kind: language,     practices: [Wiki/Programming/Python] }
  fastapi:   { kind: framework,    practices: [Wiki/Programming/Python/FastAPI Testing Patterns.md] }
  hexagonal: { kind: architecture, practices: [Wiki/Programming/System Design/Hexagonal Architecture Pattern.md] }
  nextjs:    { kind: framework,    practices: [Wiki/Programming/Next.js] }
  react:     { kind: library,      practices: ["Wiki/Programming/React Best Practices"] }
stacks:
  fastapi-service:                  # Python + FastAPI + hexagonal
    components: [python, fastapi, hexagonal]
    owns: ["src/**/*.py", "tests/**/*.py", "pyproject.toml"]
    gates: ["uv run ruff check", "uv run mypy"]
    agent: { model: haiku, effort: low, skills: [test-driven-development] }
    enabled: false
  nextjs-app:                       # Next.js + React
    components: [nextjs, react]
    owns: ["app/**", "components/**"]
    gates: ["npm run lint", "npm run typecheck"]
    enabled: false
```
- A component has a `kind` from: language, framework, library, tool, architecture, infrastructure, data. The kind is a label for reports and for the prompt; it does not change behavior.
- Practice paths are relative to the knowledge root. A component can be reused by many stacks, so the Python pages are written once.
- The order of `components` is the precedence. When two pages disagree, the later component wins, so a framework overrides its language. The worker prompt says so.
- `owns` globs must not overlap between stacks. `enabled` defaults to false; a disabled stack still labels tickets but uses the generic agent. A person sets `enabled: true` after the comparison in S8.

### S4: Ticket stack selection
A ticket may carry `stack: fastapi-service`. Without it the stack is the one whose `owns` globs match every owned file. Rules, as a table: unknown stack name; owned files that match two stacks; owned files that match none when any stack is declared and the ticket lists no `stack: generic`. A failure names the ticket and the files. `generic` is the built-in no-stack choice.

### S5: Snapshot with a manifest
At the start of a run the factory copies the pages of the stack's components, in component order, to `.factory/<change>/_practices/<stack>/<component>/` and writes `manifest.json` (source root, component, page path, SHA-256, size). A page shared by two components is copied once and lists both. The worker prompt lists the local files. The dispatch record stores the manifest hash, so a result can be tied to the exact practices. The copy is bounded by `max_practice_pages` (default 12) and `max_practice_bytes`; the index lists every page, and the prompt tells the worker to read only the pages that match the ticket.

### S6: The stack dev agent contract
The stack worker prompt is a YAML file with the five parts:

| Part | Content |
|---|---|
| Job | build only this ticket, in this stack, using the listed gate |
| Toolbox | the practice index, the stack gate commands, the installed skills |
| Rules | "follow the practice pages that apply; if two disagree, stop and ask"; the owned-files rule |
| Check | run the stack gate before finishing; list which practice pages were applied |
| Feedback | the worker writes `practices_used` and `practices_unclear` in its result so a person or milestone 7 can improve the pages |


### S7: Gate union
The engine runs `gates.commands` and then the stack's `gates`. Stray-file rules and failure hashing are unchanged. Lint and type rules that encode a practice (for example a ban on a bare `except`) belong in the stack gate; this change ships the mechanism and one example set for the `fastapi-service` stack, not a rule catalogue.

### S8: A stack agent must earn its place, from real tickets
The evidence is the run records, not a judge. `factory eval from-runs --by stack` groups tickets by the stack recorded in their dispatch records and by whether the stack agent or the generic agent built them. The enable rule, written in `docs/`:

| Condition | Default |
|---|---|
| Tickets per arm (stack agent, generic agent) | at least 10 |
| First-pass rate of the stack agent | not lower than the generic agent's |
| Retries plus escalations per ticket | not higher than the generic agent's |
| Tokens per ticket | at most 1.5 times the generic agent's |
| Owner sign-off | required; the owner sets `enabled: true` |

Tickets come from real work, or from replaying stored tickets with each arm: the same ticket file, a clean worktree and the normal build cost. The numbers are a starting rule and the owner can change them. Until the sample is reached the report says "not enough data". The comparison also lists the practice pages the workers reported as used and as unclear, so the owner reads where a page failed and edits it in the second brain.

### S9: Practices reach the agent as code first
The strongest path from a practice to an agent is a deterministic check, because it costs no tokens and cannot be argued with. When a practice can be a lint or type rule (a ban on a bare `except`, a required return type), the stack records it in its gate commands and the practice page stays as the reason. Prose is the fallback. A judged score of "followed the practice" is advisory only (see `add-factory-evals` E1) and never enables or disables a stack.

### S10: Ports and layout
Hexagonal. New ports: `PracticeSource`, `KnowledgeRoot` (resolve and validate). Domain: `Component`, `Stack`, `PracticePage`, `PracticeManifest`, stack-selection rules as a rule table. Application: snapshot, selection, prompt rendering. The engine does not import the markdown adapter; `wiring.py` does.

## Risks / Trade-offs

- Practice pages cost context tokens, and the 24,000-token fixed cost per `claude -p` call already dominates small tickets. The cap and the S8 token ratio control it.
- Prose practices drift from code. Prefer lint rules, and let the checks, not the prompt, carry the opinion.
- A second brain page can be wrong or stale. `min_confidence` and the recorded manifest hash make that visible, and a person owns the content.
- Run records start small and cover only the tickets given. Show counts and ticket size, require the sample minimum and treat one flip as noise.
- A stack agent may do no better than the generic one. The default is `enabled: false`, so the change costs nothing until data says otherwise.

## Migration Plan

Schema 3 adds optional `knowledge` and `stacks` blocks. A project with neither behaves exactly as before. `factory upgrade` shows the plan and asks.

## Open Questions

None. The owner decided: the knowledge root is a local path only, and a language is a component, not a stack.
