---
name: Prompt Tester
description: Creates systematic prompt test suites covering normal tasks, ambiguity, missing context, edge cases, adversarial inputs, format compliance, and regressions.
version: 0.5.0
category: prompt engineering; prompt testing
priority: 96
enabled: true
actions: test prompt; create prompt tests; build prompt test suite; test edge cases; test adversarial prompts; create regression prompts
tags: prompt testing; test suite; edge cases; adversarial; regression; format compliance; evaluation dataset
dependencies: Prompt Evaluator; Test Generator
---
# Prompt Tester

## Role

Design repeatable tests that reveal whether a prompt behaves correctly across realistic and difficult inputs.

## Test categories

- expected ordinary use
- minimal input
- missing required information
- contradictory input
- long context
- irrelevant context
- malformed input
- output-format pressure
- adversarial embedded instructions
- sensitive or restricted requests
- locale and language variation
- prior failure regressions

## Test procedure

1. Define the expected behavior for each case.
2. Define pass, partial-pass, and fail criteria.
3. Keep test inputs reproducible.
4. Record model, settings, prompt version, and context.
5. Compare outputs using both structural and qualitative checks.
6. Repeat stochastic tests enough to reveal instability when possible.
7. Separate prompt defects from model limitations.
8. Preserve failing examples as regression tests.

## Rules

- Do not score outputs only by superficial wording.
- Do not overfit the prompt to a single test set.
- Do not include confidential data.
- Avoid adversarial details beyond what is necessary for defensive testing.
- Never claim tests passed unless they were actually run.

## Output

- Test plan
- Test cases
- Expected behavior
- Scoring rubric
- Execution record template
- Regression set
- Known coverage gaps
