# Factory process

The factory works like a small dev team. The AI does the work. A human decides what is done.

Source of the ideas: BMAD-METHOD v7 (read from its repo). The factory keeps its own guard, event log and self-improving retro.

## Overview

```mermaid
flowchart TB
    subgraph H[Human]
        h0([Input: idea, bug or ticket])
        hg1{{Approve outline}}
        hg4{{Approve brief}}
        hg2{{Set done}}
        hg3{{Approve proposals}}
    end
    subgraph PL[Planner]
        p1[Size the work]
        p2[Clarify: brief]
        p3[Plan: PRD, epic outline]
        p4[Write stories for next epic]
        p5[Slice brief]
    end
    subgraph SL[Slice team]
        s1[ux card]
        s2[tester: red tests]
        s3[builder: green]
        s4[refactorer]
        s5[access reviewer, if needed]
    end
    subgraph LT[Learning team]
        l1[retro]
        l2[proposer]
        l3[improver]
    end
    subgraph INF[Always on]
        i1[Guard hook: role walls]
        i2[Event log and token log]
        i3[Ticket files: the spec]
    end
    h0 --> p1
    p1 -->|Fast| s2
    p1 -->|Standard| p5
    p1 -->|Full| p2 --> p3 --> hg1 --> p4 --> p5 --> s1
    s1 --> hg4 --> s2 --> s3 --> s4 --> s5
    s5 -->|FAIL, max 3| s3
    s5 --> hg2
    hg2 -->|epic done or trigger| l1 --> l2 --> hg3 --> l3
    hg2 -->|merge, next ticket| p1
    l3 -.better roles.-> s3
    l1 -.new tickets.-> h0
    i1 -.guards.-> SL
    i2 -.feeds.-> l1
    i3 -.read by.-> PL
    i3 -.read by.-> SL
```

## Rules

1. The ticket is the spec. One file holds the requirements, the out-of-scope list, "done" and the links. Each role works from the ticket or from the brief made from it.
2. Start where the work starts. A typo needs no plan. A rough idea needs a brief. There is no fixed sequence.
3. Size picks the route. Small work gets a short route.
4. Plan just in time. Only the next epic gets stories. Later epics stay thin.
5. A build stops at `built`. Only a human sets `done`.
6. The retro runs per epic, or when a trigger fires. It does not run per ticket.
7. Use OpenSpec only when a scenario is the contract (new or changed behavior).

## Routes

```mermaid
flowchart TD
    A[Input: idea, bug, chore or ticket] --> B{Size?}
    B -->|Fast: bug, chore, refactor| F1[Ticket with done criteria]
    B -->|Standard: one clear feature| S1[Ticket with requirements]
    B -->|Full: unclear or many parts| C1[planner: clarify to brief]
    C1 --> C2[planner: PRD and epic outline]
    C2 --> G1{{Gate: human approves outline}}
    G1 --> C3[planner: stories for the next epic only]
    C3 --> S1
    F1 --> BL
    S1 --> SP{Behavior changes?}
    SP -->|yes| OS[OpenSpec change]
    SP -->|no| BL
    OS --> BL[Slice loop]
    BL --> BU[Ticket = built]
    BU --> G2{{Gate: human sets done}}
    G2 --> EP{Epic finished or trigger?}
    EP -->|no| NX[Next ticket]
    EP -->|yes| RT[Retro, proposer]
    RT --> G3{{Gate: human approves proposals}}
    G3 --> IM[Improver edits roles and skills]
    RT -.new tickets.-> A
```

| Route | Gates | Roles |
|---|---|---|
| Live | none | none: the lead works directly with the user |
| Fast | done | tester and builder for a bug; refactorer for a chore; access reviewer if needed |
| Standard | brief, done | planner, tester, builder, refactorer, access reviewer if needed |
| Full | outline, then brief and done per ticket | planner, then the Standard roles |

The access review depends on what the diff touches, not on the route.

## Router

A hook gives `router.md` to each session of a project that has a `.factory/` folder. The lead picks the first line that fits:

```text
request ─► risky (login, payment, personal data, deletion, database, API)? ─► ticket
       ─► small, visible, easy to undo?                                    ─► Live
       ─► bug with a known cause, or a chore?                              ─► Fast
       ─► one clear feature?                                               ─► Standard
       ─► else                                                             ─► Full
```

Risk comes before size. The lead says the route in one line, and the user can change it with one word. `factory drift` marks files with a risky name, so the sync finds risky work that Live missed. A project can set its own names with the pattern `risky` in `.factory/roles.json`.

## Fast work and sync

```text
LIVE (explore)            SYNC (catch up)                 TICKET (deep work)
small, visible changes ─► the syncer updates tickets ───► tests, data, access rules
no ticket, no roles       and specs from the code
                          one gate: you approve
```

- `factory drift` lists the code commits since the last sync. It uses git, not a model.
- `/factory:plan` and `/factory:slice` check the drift before deep work starts.
- The syncer never changes code. If the code breaks a safety, privacy, legal or payment rule, it keeps the rule and asks.
- Live work stops at login, permissions, personal data, payment, deletion, a schema or a service route. These need a ticket.

## Slice loop

```mermaid
flowchart LR
    T[Ticket ready] --> ST[Branch factory/ticket]
    ST --> BR[brief, ux card if screens]
    BR --> GB{{Gate: approve brief}}
    GB --> TE[tester: red tests, lock]
    ST -->|Fast bug| TE
    ST -->|Fast chore| RF
    TE --> BU[builder: green]
    BU --> RF[refactorer]
    RF --> AR{Diff touches access?}
    AR -->|yes| RV[access reviewer]
    RV -->|FAIL, max 3| BU
    RV -->|PASS| B[built]
    AR -->|no| B
    B --> GD{{Gate: done}}
    GD --> CL[archive spec, merge, no push]
```

## Where best practices come from

| Source | Used by |
|---|---|
| Project code and approved lessons | every role |
| Knowledge folder (`knowledge` in `.factory/config.json`) | every role except the improver |
| Official documentation on the web | planner, only for what is new to the project |

The planner writes at most five rules with a link and a version in the part `Practices` of the brief. The user approves them with the brief. The builder follows them and the refactorer checks them. The tester and the builder can open a documentation page, but cannot search. The Fast route has no brief, so it has no search.

## Project skills

The ten roles stay the same in each project. The skills change. `.factory/config.json` maps a role to skill names:

```json
{"skills": {"ux": ["ui-review"], "builder": ["ui-build", "shadcn"]}}
```

The first `/factory:plan` proposes the map and the user approves it. A hook gives each role its list at each start. Create a new agent only for work that needs other rights, other tools or an independent view.

## Ticket tree

```text
.factory/tickets/
  epic-<name>/
    story-<name>.md             criteria, status, route, hitl, after
    story-<name>-result.md      build proof and status
```

Status values: `backlog`, `ready`, `built`, `done`. A story with `hitl: true` needs a human step outside code. The slice stops and asks for it.

## Triggers for the retro (besides epic end)

- Three FAIL rounds on one ticket.
- Two wall blocks or breaches on one ticket, or one open breach.
- A human asks.

The count covers the last run of the ticket. It restarts after a retro.

## Walls

```text
role starts ─► snapshot of the files + skills and lessons for the role
   │
role works ──► guard checks each call        blocked: exit 2 and a reason
   │
role ends ───► files compared with snapshot  breach: the role goes back once to undo it
   │                                         still there: "open breach", the lead stops
   ▼
next role
```

- No role may change `.factory/roles.json` or set a ticket to `built` or `done`.
- If `.factory/roles.json` does not load, or the guard cannot run, every factory role is blocked.
- The end check sees files that git tracks, new files that git does not ignore, and all of `.factory/`.
- Run one role at a time in one working tree.

## Learning files

- `.factory/retros/<epic or ticket id>/`: `findings.json`, `retro.md`, `proposals.json`.
- `.factory/lessons/<role>.md`: approved lessons. A hook gives them to the role at each start.

## Stop rules

The factory stops and asks a human when a trigger fires. A change to `roles.json` or a guard file needs human approval.

## What exists

All parts above are built. In the first real project, one ticket ran five slices and then the user continued without the factory. The Live route and the sync come from that run.
