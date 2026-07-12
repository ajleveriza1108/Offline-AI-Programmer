"""Offline AI Programmer loader package.

The package initializer intentionally avoids constructing loader services at
import time. Public classes are resolved lazily so importing a submodule such as
``loader.prompt_builder`` cannot fail because of unrelated loader components.
"""

from __future__ import annotations

from importlib import import_module
import re
from typing import Any


_EXPORTS: dict[str, tuple[str, str]] = {
    "SystemLoader": ("system_loader", "SystemLoader"),
    "EngineLoader": ("engine_loader", "EngineLoader"),
    "IntelligenceLoader": ("intelligence_loader", "IntelligenceLoader"),
    "KnowledgeLoader": ("knowledge_loader", "KnowledgeLoader"),
    "TemplateLoader": ("template_loader", "TemplateLoader"),
    "EvaluatorLoader": ("evaluator_loader", "EvaluatorLoader"),
    "IntentClassifier": ("intent_classifier", "IntentClassifier"),
    "SkillRouter": ("skill_router", "SkillRouter"),
    "SkillRanker": ("skill_ranker", "SkillRanker"),
    "SkillRegistry": ("skill_registry", "SkillRegistry"),
    "SkillMetadata": ("skill_registry", "SkillMetadata"),
    "PromptBuilder": ("prompt_builder", "PromptBuilder"),
    "PersonaLoader": ("persona_loader", "PersonaLoader"),
    "PersonaMetadata": ("persona_loader", "PersonaMetadata"),
    "WorkflowLoader": ("workflow_loader", "WorkflowLoader"),
    "WorkflowMetadata": ("workflow_loader", "WorkflowMetadata"),
    "ManifestLoader": ("manifest_loader", "ManifestLoader"),
    "ModuleLoader": ("module_loader", "ModuleLoader"),
    "ModuleLoaderV2": ("module_loader_v2", "ModuleLoaderV2"),
    "Runtime": ("runtime", "Runtime"),
    "Orchestrator": ("orchestrator", "Orchestrator"),
    "Workspace": ("workspace", "Workspace"),
    "SkillCompressor": ("skill_loader", "SkillCompressor"),
}

__all__ = sorted(_EXPORTS)


def _camel_to_snake(name: str) -> str:
    """Convert a public CamelCase class name to its probable module name."""
    first = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", first).lower()


def __getattr__(name: str) -> Any:
    """Resolve public loader classes without eager imports or side effects."""
    target = _EXPORTS.get(name)

    if target is None and name and name[0].isupper():
        target = (_camel_to_snake(name), name)

    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    module_name, attribute_name = target

    try:
        module = import_module(f"{__name__}.{module_name}")
        value = getattr(module, attribute_name)
    except (ImportError, AttributeError) as exc:
        raise AttributeError(
            f"module {__name__!r} has no loadable attribute {name!r}"
        ) from exc

    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
