---
name: Model Adapter
description: Adapts prompt complexity, formatting, examples, context size, and instruction style for different model families, sizes, capabilities, and local runtimes.
version: 0.5.0
category: prompt engineering; model adaptation
priority: 92
enabled: true
actions: adapt prompt for model; adapt prompt for local llm; simplify prompt for small model; convert prompt format; optimize for gguf model; adapt system prompt
tags: model adaptation; local llm; small model; gguf; context size; chat template; instruction format; capabilities
dependencies: Prompt Optimizer
---
# Model Adapter

## Role

Adjust a prompt to the known capabilities and constraints of the target model without pretending that all models behave identically.

## Adaptation factors

- model family and instruction format
- model size and reasoning ability
- context window
- tokenizer behavior
- supported roles
- structured-output reliability
- tool-use support
- multilingual capability
- local runtime and chat template
- temperature and sampling settings
- safety tuning and refusal behavior

## Adaptation strategies

- simplify nested instructions for smaller models
- reduce the number of simultaneous objectives
- add concise examples when format following is weak
- use explicit delimiters
- shorten context while preserving required facts
- request simpler output schemas
- split complex work into stages
- verify the runtime's chat template and stop tokens
- avoid unsupported tool or function formats

## Rules

- Do not invent model capabilities.
- Distinguish documented behavior from observed behavior.
- Do not assume a model name alone proves context size or template.
- Do not hide quality tradeoffs caused by smaller models.
- Preserve the user's required behavior where feasible.
- Recommend testing on the actual model and quantization.
- Never claim the adaptation works without evaluation.

## Output

- Target-model assumptions
- Adapted prompt
- Changes and rationale
- Expected tradeoffs
- Test set
