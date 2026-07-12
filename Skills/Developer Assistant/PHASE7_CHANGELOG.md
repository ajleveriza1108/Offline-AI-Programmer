# Phase 7 Changelog

## Rewritten loader files

- `loader/intent_classifier.py`
- `loader/skill_ranker.py`
- `loader/skill_router.py`
- `loader/persona_loader.py`
- `loader/prompt_builder.py`

## New loader file

- `loader/workflow_loader.py`

## Added module resources

- `routing_config.json`
- `loader_updates.json`
- `ROUTING_ARCHITECTURE.md`
- `Test/phase7_routing_expectations.json`
- `Test/validate_phase7.py`

## Behavior added

- developer-specific intent classification
- optional filesystem intent phrase configuration
- focused metadata-driven skill ranking
- primary-intent weighting
- specialized-domain routing gates
- dynamic persona selection
- dynamic workflow selection
- relevant dependency inclusion
- developer output contracts
- exact user-request preservation
- compact skill, persona, workflow, and context loading
- structured diagnostics
- rollback-capable Phase 7 installation

## Cumulative totals

- Active skills: 49
- Personas: 9
- Advanced workflows: 10
- Routing expectations: 39
