## 1. Observability and loop guards

- [ ] 1.1 Implement typed events, per-dispatch metrics with null for unavailable tokens and cost, and `factory status` derived from the record; verify a fixture run shows each ticket's last event and that a missing cost stays null.
- [ ] 1.2 Implement the loop-guard rule table (repeat failure, review ping-pong, stage re-entry, spike loop, gate-block cap, stall, circuit breaker) with every threshold from configuration; verify each guard escalates, pauses or stops with a record and none retries silently.
- [ ] 1.3 Implement output normalization before hashing and test it with recorded failures that differ only by timestamps and paths; verify identical failures hash the same.
- [ ] 1.4 Implement the optional exporter port, off by default; verify no event leaves the machine without it.
- [ ] 1.5 Trip each guard in a scratch repository with a seeded failing ticket, a seeded reviewer reject loop and a silent worker; verify each ends escalated, paused or stopped and that `factory status` shows it.
