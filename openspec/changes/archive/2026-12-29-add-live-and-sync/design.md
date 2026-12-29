# Design

- Code finds the drift, a model reads its meaning. Git gives the same answer each time and costs no tokens.
- The sync point is a commit id in `.factory/sync.json`. If the history is rewritten, the first ticket commit is the sync point.
- The sync does not run after each small change. That would bring the cost back.
- The plan follows the code, because the user accepted the code. Safety, privacy, legal and payment rules are the exception.
- The router is a short text, not a second model. A second model adds a wait and a cost to each message.
- The risky names find a mistake after the work, by file name only.
- The Live limits are prompt rules. The guard does not limit the main session.
