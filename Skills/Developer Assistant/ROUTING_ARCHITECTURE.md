# Phase 7 Routing Architecture

```text
User request
    |
    v
IntentClassifier
    |
    +-- built-in developer patterns
    +-- routing_config.json phrases and domains
    |
    v
SkillRanker
    |
    +-- skill name
    +-- aliases
    +-- actions
    +-- tags
    +-- categories
    +-- description
    +-- priority
    |
    v
SkillRouter
    |
    +-- maximum 4 directly relevant skills
    |
    v
PromptBuilder dependency resolution
    |
    +-- maximum 6 skills including dependencies
    |
    +--> PersonaLoader -> personas.json
    |
    +--> WorkflowLoader -> workflows.json
    |
    v
Developer prompt assembly
    |
    +-- system identity
    +-- selected persona
    +-- selected workflow
    +-- active skills
    +-- detected intents
    +-- optional context
    +-- exact user request
    +-- developer output contract
    +-- operating rules
```

## Routing principles

- Skill files remain authoritative.
- Skill selection is driven by filesystem metadata rather than a hard-coded file list.
- Specialized prompt and browser skills require a matching domain signal.
- The classifier's primary intent receives the strongest ranking weight.
- Generic words such as `debug`, `test`, `review`, and `prompt` cannot activate every specialist with a similar word.
- Direct skills are protected when dependencies are added.
- The complete user request is never compressed or normalized by PromptBuilder.
- Optional resources are shortened before the request is considered against the character budget.
- Diagnostics go to Python data structures or stderr and do not intentionally write machine-breaking text to stdout.

## Backward-compatible interfaces

Phase 7 preserves the primary interfaces used by the existing runtime:

```python
IntentClassifier.extract(prompt)
SkillRouter.initialize(module_path)
SkillRouter.route(prompt, limit=None)
PromptBuilder.build(prompt, context="")
PromptBuilder.preview(prompt, context="")
PromptBuilder.diagnostics(prompt, context="")
PromptBuilder.clear()
```

## Filesystem configuration

`routing_config.json` can extend intent phrases and domain mappings without editing Python.

`personas.json` and `workflows.json` define selectable resources and their referenced skills.

## Limits

Phase 7 validates routing and prompt assembly. Full runtime, server bridge, frontend, and regression testing is completed in Phase 8.
