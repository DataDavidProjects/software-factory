# Design

## Context

Hooks do not know the ticket of a role. The lead logs `slice_start` with the ticket id.

## Goals / Non-Goals

**Goals:** no unreviewed access change, and a clear start and end for each ticket.

**Non-Goals:** parallel tickets, a push or a pull request.

## Decisions

1. **Review last.** A change after a PASS is not reviewed. After a FAIL the builder fixes the code and the reviewer runs again.
2. **One gate for done and merge.** Two questions about the same diff add no safety.
3. **An event belongs to the last ticket that started.** This needs no change to the hooks, because one ticket runs at a time.

## Risks / Trade-offs

- The lead decides if a diff touches access. The skill tells it to run the review when it is not sure.
