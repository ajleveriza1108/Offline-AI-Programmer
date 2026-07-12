from __future__ import annotations

import importlib.util
import json
import re
import sys
import types
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional


@dataclass
class MiniSkill:
    name: str
    path: Path
    category: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    priority: int = 50
    enabled: bool = True
    dependencies: List[str] = field(default_factory=list)
    description: str = ""
    aliases: List[str] = field(default_factory=list)
    score: float = 0.0


class MiniRegistry:
    def __init__(self, module_root: Path) -> None:
        self.module_path = module_root.resolve()
        self.skills: Dict[str, MiniSkill] = {}

        registry = read_json(self.module_path / "skills.json")
        entries = registry.get("skills")
        if not isinstance(entries, list):
            raise AssertionError("skills.json must contain a skills list")

        for entry in entries:
            if not isinstance(entry, dict):
                raise AssertionError("Every skill entry must be an object")

            name = str(entry.get("name") or "").strip()
            relative = str(entry.get("file") or entry.get("path") or "").strip()
            if not name or not relative:
                raise AssertionError(f"Skill entry missing name or file: {entry}")

            path = self.module_path / relative
            if not path.is_file():
                raise AssertionError(f"Registered skill file is missing: {relative}")

            skill = MiniSkill(
                name=name,
                path=path,
                category=list(entry.get("category", []) or []),
                actions=list(entry.get("actions", []) or []),
                tags=list(entry.get("tags", []) or []),
                priority=int(entry.get("priority", 50)),
                enabled=bool(entry.get("enabled", True)),
                dependencies=list(entry.get("dependencies", []) or []),
                description=str(entry.get("description") or ""),
                aliases=list(entry.get("aliases", []) or []),
            )
            key = self._key(name)
            if key in self.skills:
                raise AssertionError(f"Duplicate skill name: {name}")
            self.skills[key] = skill

    @staticmethod
    def _key(value: Any) -> str:
        return " ".join(
            str(value or "")
            .strip()
            .lower()
            .replace("_", " ")
            .replace("-", " ")
            .split()
        )

    def get(self, name: Any) -> Optional[MiniSkill]:
        return self.skills.get(self._key(name))

    def exists(self, name: Any) -> bool:
        return self.get(name) is not None

    def enabled(self) -> List[MiniSkill]:
        return [skill for skill in self.skills.values() if skill.enabled]

    def all(self) -> List[MiniSkill]:
        return list(self.skills.values())

    def names(self) -> List[str]:
        return sorted(skill.name for skill in self.skills.values())

    def statistics(self) -> Dict[str, int]:
        return {"skills": len(self.skills), "enabled": len(self.enabled()), "errors": 0}

    def categories(self) -> List[str]:
        return sorted({value for skill in self.skills.values() for value in skill.category})

    def actions(self) -> List[str]:
        return sorted({value for skill in self.skills.values() for value in skill.actions})

    def tags(self) -> List[str]:
        return sorted({value for skill in self.skills.values() for value in skill.tags})

    def clear(self) -> None:
        self.skills.clear()

    def __len__(self) -> int:
        return len(self.skills)

    def __iter__(self):
        return iter(self.skills.values())


class MiniRouter:
    def __init__(self, registry: MiniRegistry, classifier: Any, ranker: Any, module_root: Path) -> None:
        self.registry = registry
        self.classifier = classifier
        self.ranker = ranker
        self.module_path = module_root.resolve()
        self.ready = True

    def route(self, prompt: Any, limit: int = 4):
        intent_data = self.classifier.extract(prompt)
        return self.ranker(
            self.registry,
            str(prompt or ""),
            intent_data.get("intents", []),
            limit=limit,
        )

    def names(self, prompt: Any, limit: int = 4) -> List[str]:
        return [skill.name for skill in self.route(prompt, limit)]

    def diagnostics(self, prompt: Any, limit: int = 4) -> Dict[str, Any]:
        intent_data = self.classifier.extract(prompt)
        skills = self.route(prompt, limit)
        return {
            **intent_data,
            "skills": [
                {
                    "name": skill.name,
                    "score": float(getattr(skill, "score", 0.0)),
                    "priority": skill.priority,
                }
                for skill in skills
            ],
        }


@dataclass
class Environment:
    module_root: Path
    loader_root: Path
    registry: MiniRegistry
    classifier: Any
    ranker: Any
    router: MiniRouter
    personas: Any
    workflows: Any
    builder: Any
    modules: Dict[str, Any]


def read_json(path: Path) -> Dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise AssertionError(f"Expected a JSON object: {path}")
    return data


def parse_frontmatter(path: Path) -> Dict[str, str]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    match = re.search(r"(?s)^\s*---\s*(.*?)\s*---(?:\s|$)", text)
    if not match:
        return {}

    result: Dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip().lower()] = value.strip().strip("\"'")
    return result


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@contextmanager
def load_environment(module_root: Path) -> Iterator[Environment]:
    module_root = module_root.resolve()
    loader_root = module_root.parents[1] / "loader"

    names = (
        "intent_classifier",
        "skill_ranker",
        "persona_loader",
        "workflow_loader",
        "skill_router",
        "prompt_builder",
    )
    previous = {name: sys.modules.get(name) for name in names}

    try:
        intent_module = load_module("intent_classifier", loader_root / "intent_classifier.py")
        ranker_module = load_module("skill_ranker", loader_root / "skill_ranker.py")
        persona_module = load_module("persona_loader", loader_root / "persona_loader.py")
        workflow_module = load_module("workflow_loader", loader_root / "workflow_loader.py")

        stub = types.ModuleType("skill_router")
        stub.SkillRouter = object
        sys.modules["skill_router"] = stub
        prompt_module = load_module("prompt_builder", loader_root / "prompt_builder.py")

        registry = MiniRegistry(module_root)
        classifier = intent_module.IntentClassifier()
        classifier.load_config(module_root / "routing_config.json")
        ranker = ranker_module.SkillRanker()
        router = MiniRouter(registry, classifier, ranker, module_root)
        personas = persona_module.PersonaLoader(module_root)
        workflows = workflow_module.WorkflowLoader(module_root)
        builder = prompt_module.PromptBuilder(router)

        yield Environment(
            module_root=module_root,
            loader_root=loader_root,
            registry=registry,
            classifier=classifier,
            ranker=ranker,
            router=router,
            personas=personas,
            workflows=workflows,
            builder=builder,
            modules={
                "intent_classifier": intent_module,
                "skill_ranker": ranker_module,
                "persona_loader": persona_module,
                "workflow_loader": workflow_module,
                "prompt_builder": prompt_module,
            },
        )
    finally:
        for name, value in previous.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


def dependency_cycles(mapping: Dict[str, List[str]]) -> List[List[str]]:
    cycles: List[List[str]] = []
    visiting: List[str] = []
    visited: set[str] = set()

    def visit(name: str) -> None:
        if name in visited:
            return
        if name in visiting:
            index = visiting.index(name)
            cycles.append(visiting[index:] + [name])
            return

        visiting.append(name)
        for target in mapping.get(name, []):
            visit(target)
        visiting.pop()
        visited.add(name)

    for name in mapping:
        visit(name)
    return cycles


def project_root(module_root: Path) -> Path:
    return module_root.resolve().parents[1]


def installed_project_available(module_root: Path) -> bool:
    root = project_root(module_root)
    return (
        (root / "loader" / "__init__.py").is_file()
        and (root / "loader" / "skill_registry.py").is_file()
        and (root / "loader" / "module_loader.py").is_file()
    )
