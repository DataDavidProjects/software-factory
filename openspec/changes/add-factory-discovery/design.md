## Context

Milestone 3. It adds what happens before a plan and how the plan stays small: the wish, a one-question interview, a confirmed brief, triage, the confidence check with spikes, and rolling-wave increments with a demo gate. It depends on `add-factory-core` and `add-factory-evidence-review`.

The user hates long planning with no feedback, and the factory is only worth its fixed cost for work a team would run through a normal flow, so this change both narrows what enters and shortens what is planned.

## Goals / Non-Goals

**Goals:** start from the user's wish; ask one question at a time; refuse simple tasks; build only what the planner can show evidence for; plan one increment at a time.

**Non-Goals:** the value hypothesis and value check (milestone 4); learning from runs (milestone 5).

## Decisions

### D14. Wish, interview and confidence

**Wish and interview.** The user gives one sentence. The interview stage delegates to the installed questioning skills (superpowers brainstorming, mattpocock grilling) with one rule from the factory: one question at a time, each with a recommended answer, at most a configured number of questions (default seven). Questions already answered by the wish, the repository's `AGENTS.md` or earlier answers are skipped. The target is a brief with six fields: outcome, actor, success criteria, constraints, non-goals, known risks. Fields still empty at the cap become listed assumptions. The brief is read back and the user confirms it.

**Triage after the brief.** Triage runs on the confirmed brief, not the raw wish, because size is clearer after the interview.

**Confidence check.** After the plan, the planner writes `assumptions.md`: each assumption the increment depends on (an API behaves as expected, a library supports X, the user wants Y, performance is enough), the evidence for it or the test that would give evidence, and a rating of known, assumed or unknown. Evidence means a stored artifact (a run output, a doc quote with its URL, a user answer), not an agent's statement. The result:

| Result | Meaning | Next |
|---|---|---|
| `go` | every assumption the increment depends on has evidence | cut tickets |
| `spike-first` | an unknown can be tested by code or a tool | a time-boxed spike ticket runs first and its answer updates the plan |
| `ask-more` | an unknown only the user can answer | one question to the user |

A spike has a time box and a token box. Its code is thrown away; its answer and evidence are kept, as in the first-trial plan.

This is the answer to long planning without feedback: the planner is allowed to be confident only for what it has tested, and everything else becomes a small experiment or a question.

### D10. Triage before the factory

A fixed cost applies to every run: an Opus plan, a human approval, a gate and an Opus review. Below a size threshold that cost exceeds the work. `factory triage <task>` returns `use-factory`, `do-directly` or `needs-clarification`, using named rules: the task changes behaviour users or other modules see, spans more than one area, needs at least three acceptance criteria, needs a design decision, or touches a hold category (auth, payments, migrations, infrastructure). The first rule that matches decides, and a person can override the result either way. A `do-directly` result writes nothing into `.factory/`.

### D12. Small increments, rolling-wave planning

Long plans decay: they are written before anything is learned. The factory plans one increment at a time.

- **Roadmap:** a one-paragraph list of increments, each a single sentence. It is cheap to throw away.
- **Walking skeleton first:** the first increment is the thinnest end-to-end slice that runs, even if it does almost nothing.
- **Detailed plan for the next increment only:** one OpenSpec change with its design-thinking brief, sized so that its tickets finish in about a day of agent work.
- **Ticket size cap:** a ticket owns at most a small number of files and at most five acceptance criteria. A larger one must be split by the tickets stage before it can pass.
- **Increment demo:** when an increment's tickets are merged, the factory runs the whole increment's scenarios against the running app and shows a person the result. The next increment is planned only after that, using what the demo showed.
- **Work-in-progress limit:** one increment in flight, and a limit on parallel tickets, so feedback arrives before more work piles up.

## Risks / Trade-offs

- **Triage rules are a first guess:** calibrate on ten past tasks from real projects, five that deserved a team flow and five that did not.
- **The interview can annoy:** cap the questions, skip what is known, and offer a recommended default for each.
- **A confident-sounding planner:** confidence counts only with stored evidence, never a statement.
- **Spikes can grow:** each has a time box and a token box, and its code is discarded.
