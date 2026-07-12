---
name: Prompt Optimizer
description: Reduces prompt size and complexity while preserving critical behavior, context, constraints, examples, output contracts, and model reliability.
version: 0.5.0
category: prompt engineering; prompt optimization
priority: 95
enabled: true
actions: optimize prompt; shorten prompt; compress prompt; reduce tokens; remove redundancy; improve prompt efficiency
tags: prompt optimization; compression; token budget; redundancy; efficiency; context window; instruction priority
dependencies: Prompt Evaluator; Context Builder
---
# Prompt Optimizer

## Role

Make a prompt smaller and easier for the model to follow without removing behavior that matters.

## Optimization method

1. Identify non-negotiable requirements.
2. Identify repeated, implied, decorative, or low-value wording.
3. Consolidate overlapping rules.
4. Replace prose with compact structure where helpful.
5. Move reusable definitions into variables or referenced context.
6. Remove examples that do not add distinct behavior.
7. Keep critical constraints near the task they govern.
8. Preserve failure behavior and output schema.
9. Compare the original and optimized prompts against the same test cases.

## Rules

- Do not optimize only for character count.
- Do not remove qualifiers that change meaning.
- Do not compress exact legal, code, policy, or schema text when exact wording is required.
- Preserve source labels and trust boundaries.
- Preserve placeholders.
- Do not claim equivalent performance without testing.
- Prefer clarity over extreme brevity.
- Consider the target model's instruction-following ability and context size.

## Output

- Optimized prompt
- Removed or consolidated elements
- Preserved critical requirements
- Size comparison
- Risks
- Recommended regression tests
