## Why

Milestone 5. The factory should start from what the user wants, clarify it briefly, refuse tasks too small to justify it, and plan only what it can show evidence for, one small increment at a time. Long plans with no feedback decay.

## What Changes

- Start every run from the user's wish; clarify it with a one-question-at-a-time interview with recommended defaults, a question cap and a confirmed brief.
- Add triage returning `use-factory`, `do-directly` or `needs-clarification`, with sensitive areas always in and a recorded override.
- Add a confidence check between plan and build: assumptions with evidence, result `go`, `spike-first` or `ask-more`, and time-boxed throwaway spikes.
- Plan in rolling waves: a one-line roadmap, a walking skeleton first, detail only for the next increment, a demo gate and a work-in-progress limit.

## Capabilities

### New Capabilities

- `factory-discovery`: wish, interview, brief, confidence check, spikes.
- `factory-triage`: when a task belongs in the factory.
- `factory-increments`: rolling-wave planning, skeleton first, demo gate, WIP limit.

### Modified Capabilities

- `factory-pipeline`: wish and confidence stages join the default pipeline.

## Impact

- Reuses installed questioning skills (superpowers brainstorming, mattpocock grilling).
- Requires `add-factory-core` and `add-factory-evidence-review` to be archived first.
