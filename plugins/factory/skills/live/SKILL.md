---
name: live
description: Make small, fast changes directly, with no ticket, no roles and no gates. Use when the user reacts to a visible result (page feedback, copy, spacing, style, layout), says fast or quick, or asks for a small change that is easy to undo.
---
Work directly with the user. You make the change yourself. Do not call the factory roles and do not write a ticket.

Start the first reply with `Live:` and the reason in a few words, so the user knows that the factory roles do not run.

## Loop

1. Change only what the user asks. Reuse what exists. Follow the design file and the code style of the project.
2. Check it fast: the typecheck or lint of the files you changed, and the tests that cover them. For a screen, look at it at one phone width and one desktop width.
3. If a test fails because the user changed the wanted result, change the test and say so. If it fails for another reason, fix the code.
4. Commit one request at a time on the current branch. Never push.
5. Reply in one or two lines: what changed and where to look.

Do not write new tests while the look still changes. The sync lists what needs a test later.

If the user gives many independent changes at once and asks for speed, you may give them to parallel agents. Give each agent different files.

## Stop and propose a ticket

Stop before you change one of these, and propose `/factory:plan` in one sentence:

- login, permissions, admin, personal data, payment or deletion
- a database schema, a public API or a new service route
- behavior that a person cannot see and check at once

If the user still wants it now, use a Fast ticket. The access review must run.

## End

When the user stops, or moves to deep work, propose `/factory:sync` in one line. Do not run it between small changes.
