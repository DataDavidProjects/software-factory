# Design

## Context

A shell rule cannot see each way to write a file. A role can use Python, for example.

## Goals / Non-Goals

**Goals:** find each change outside the limits of a role, for any tool.

**Non-Goals:** several roles at the same time in one working tree. Files that git ignores outside `.factory/`.

## Decisions

1. **Check at the end, not only before.** `SubagentStart` saves file hashes. `SubagentStop` compares them. Exit code 2 sends the role back once. `stop_hook_active` stops a loop.
2. **The hook never reverts a file.** An automatic revert could delete work of the user.
3. **Lessons, not edits to the plugin.** An update of the plugin deletes changes in its folder. A project file survives and a hook injects it.
4. **The role table rule is in code.** A role that edits the table could remove a rule that lives in the table.

## Risks / Trade-offs

- A user edit during a role run shows as a breach. The message tells the role to undo only its own changes.
- The snapshot is in the temporary folder of the system. If it is missing, the end check does not run.
