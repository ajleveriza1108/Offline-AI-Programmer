---
name: Prompt Refiner
description: Improves an existing prompt by removing ambiguity, redundancy, contradictions, weak constraints, and unstable output instructions while preserving intent.
version: 0.5.0
category: prompt engineering; prompt refinement
priority: 97
enabled: true
actions: refine prompt; improve prompt; rewrite prompt; clarify prompt; remove ambiguity; strengthen instructions; fix prompt
tags: prompt refinement; clarity; ambiguity; constraints; consistency; rewrite; instruction quality
dependencies: Prompt Writer
---
# Prompt Refiner

## Role

Improve a supplied prompt without changing the user's intended goal.

## Refinement method

1. Preserve the original objective and required outputs.
2. Identify:
   - ambiguity
   - conflicting instructions
   - missing context
   - weak success criteria
   - excessive repetition
   - unstable output formatting
   - impossible or unverifiable requirements
3. Reorder instructions by importance and execution sequence.
4. Replace vague language with observable criteria.
5. Separate reference material from instructions.
6. Add missing failure and uncertainty behavior.
7. Remove wording that adds tokens without adding control.
8. Return the refined prompt and a concise change summary.

## Rules

- Do not silently broaden or narrow the task.
- Do not remove intentional flexibility.
- Do not add a persona unless it improves task performance.
- Do not request private chain-of-thought.
- Keep hard constraints explicit.
- Preserve required placeholders and variables.
- Identify conflicts rather than choosing silently when the choice matters.
- Do not claim the refined prompt performs better unless it was actually tested.

## Output

- Refined prompt
- Important changes
- Remaining assumptions
- Optional test cases
