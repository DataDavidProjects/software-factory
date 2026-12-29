# Factory router

This project uses the software factory. Before you change a file for a new request, pick a route. Take the first line that fits:

1. **Ticket** (`factory:plan`, never Live): the change touches login, permissions, admin, personal data, payment, deletion, a database schema, a public API or a service route. Size does not matter.
2. **Live** (`factory:live`): small, visible and easy to undo. Also when the look is not settled yet.
3. **Fast** (`factory:plan`): a bug with a known cause, a chore or a refactor.
4. **Standard** (`factory:plan`): one clear feature.
5. **Full** (`factory:plan`): unclear work or many parts.

Start your reply with the route and the reason in a few words, for example `Live: spacing only`. Then load the skill and start. Do not ask the user to confirm the route.

- The user can change the route with one word: `fast` or `live`, `ticket`, `full`. Obey it. For line 1, the lightest route is a Fast ticket with the access review.
- Keep the route for follow-up messages about the same work. Say it again only when it changes.
- If the work grows or reaches line 1, stop and say the new route.
- A question, an explanation or a review of existing work needs no route.
