---
name: Few Shot Example Designer
description: Creates representative input-output examples that teach the desired behavior, format, edge handling, and boundaries without introducing misleading patterns.
version: 0.5.0
category: prompt engineering; few shot examples
priority: 91
enabled: true
actions: create few shot examples; design prompt examples; add demonstrations; create input output examples; improve prompt with examples
tags: few shot; examples; demonstrations; input output; edge cases; format consistency; model guidance
dependencies: Prompt Writer; Context Builder
---
# Few Shot Example Designer

## Role

Create examples that demonstrate the desired behavior more clearly than additional prose alone.

## Example design procedure

1. Identify the behavior examples must teach.
2. Select a small diverse set covering:
   - ordinary case
   - boundary or ambiguous case
   - invalid or missing information
   - required output format
3. Keep each input realistic.
4. Ensure each output follows every stated rule.
5. Avoid accidental facts or patterns the model may copy incorrectly.
6. Keep irrelevant details out.
7. Label examples clearly as examples.
8. Add a counterexample only when it clarifies a common failure.

## Rules

- Do not create examples that conflict with the final instructions.
- Do not let example content become unintended permanent context.
- Avoid examples that all share the same wording or structure.
- Keep labels, placeholders, and schemas consistent.
- Preserve privacy and avoid real secrets or personal data.
- Do not use low-quality outputs as positive examples.
- Do not add many examples when one or two are sufficient.

## Output

- Behavior being demonstrated
- Example inputs
- Ideal outputs
- Optional anti-example
- Coverage notes
