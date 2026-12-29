---
name: sync
description: Bring the tickets and specs up to date with the code after fast work outside the factory. Use after a live session, when tickets or specs look old, or before a new ticket when factory drift lists commits.
---
Make the plan match the code. This skill changes no code.

1. Run `factory drift`.
   - `no drift`: tell the user and stop.
   - `no sync point`: run `factory synced`, tell the user and stop.
   - Uncommitted files: ask the user to commit them or to leave them out.
2. Run `factory:syncer` with the full output of `factory drift`.
3. **Gate:** show the user one short table: ticket or spec, old, new. Then show the questions, the missing tests and the old documents. The user approves or corrects.
4. If the report lists access changes, or `factory drift` lists risky files that change access, run `factory:reviewer` on these files. Use the change dir `.factory/sync` and the short commit id as the slice. A FAIL becomes a Fast ticket.
5. For each ticket that the report calls complete, run the tests. If they pass, set `built`. Set `done` only when the user says so.
6. If the user wants the missing tests, write one Fast ticket for all of them. Do not write one ticket per test.
7. Update an old document, for example the design file, only if the user agrees.
8. Run `factory synced`. Commit the plan files as `docs(factory): sync the plan with the code`. Never push.

If the user rejects the result, do not run `factory synced`.
