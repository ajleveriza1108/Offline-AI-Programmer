from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence


@dataclass
class WorkflowMetadata:
    name: str
    path: Path
    description: str = ""
    domains: List[str] = field(default_factory=list)
    personas: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict, repr=False)

    def text(self) -> str:
        try:
            return self.path.read_text(encoding="utf-8-sig", errors="replace").strip()
        except OSError:
            return ""


class WorkflowLoader:
    """Loads and selects filesystem-defined developer workflows."""

    def __init__(self, module_path: str | Path | None = None) -> None:
        self.module_path: Optional[Path] = None
        self.workflows: Dict[str, WorkflowMetadata] = {}
        self.errors: List[Dict[str, str]] = []
        if module_path is not None:
            self.discover(module_path)

    @staticmethod
    def _key(value: Any) -> str:
        value = str(value or "").strip().lower().replace("_", " ").replace("-", " ")
        return re.sub(r"\s+", " ", value)

    @staticmethod
    def _list(value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, (list, tuple, set)):
            values = value
        else:
            values = re.split(r"[;,|]", str(value))
        result: List[str] = []
        seen = set()
        for item in values:
            text = str(item).strip()
            key = text.lower()
            if text and key not in seen:
                seen.add(key)
                result.append(text)
        return result

    @staticmethod
    def _read_object(path: Path) -> Dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def clear(self) -> None:
        self.workflows.clear()
        self.errors.clear()

    def _error(self, stage: str, path: Path, error: Any) -> None:
        self.errors.append({"stage": stage, "path": str(path), "error": str(error)})

    def discover(self, module_path: str | Path) -> "WorkflowLoader":
        self.clear()
        root = Path(module_path).expanduser().resolve()
        self.module_path = root

        registry_path = root / "workflows.json"
        configured: List[Dict[str, Any]] = []
        if registry_path.is_file():
            try:
                data = self._read_object(registry_path)
                raw = data.get("workflows", [])
                if isinstance(raw, list):
                    configured = [item for item in raw if isinstance(item, dict)]
            except Exception as exc:
                self._error("registry", registry_path, exc)

        seen_paths = set()
        for entry in configured:
            relative = entry.get("file") or entry.get("path")
            if not relative:
                continue
            path = (root / str(relative)).resolve()
            seen_paths.add(str(path).lower())
            self._register(path, entry)

        folder = root / "Workflows"
        if folder.is_dir():
            for path in sorted(folder.rglob("*.workflow.md")):
                resolved = path.resolve()
                if str(resolved).lower() not in seen_paths:
                    self._register(resolved, {})

        return self

    initialize = discover
    load = discover

    def _register(self, path: Path, entry: Dict[str, Any]) -> None:
        if not path.is_file():
            self._error("missing", path, "Workflow file not found.")
            return

        name = str(
            entry.get("name")
            or path.name.replace(".workflow.md", "")
        ).strip()
        if not name:
            self._error("metadata", path, "Workflow name is empty.")
            return

        workflow = WorkflowMetadata(
            name=name,
            path=path,
            description=str(entry.get("description") or "").strip(),
            domains=self._list(entry.get("domains")),
            personas=self._list(entry.get("personas")),
            skills=self._list(entry.get("skills")),
            metadata=dict(entry),
        )
        self.workflows[self._key(name)] = workflow

    @classmethod
    def _tokens(cls, values: Iterable[Any]) -> set[str]:
        tokens: set[str] = set()
        for value in values:
            tokens.update(re.findall(r"[a-z0-9+#]+", cls._key(value)))
        return tokens

    def rank(
        self,
        prompt: str,
        intents: Sequence[str] | None = None,
        skills: Sequence[Any] | None = None,
        persona: Any = None,
    ) -> List[WorkflowMetadata]:
        prompt_text = self._key(prompt)
        prompt_tokens = self._tokens([prompt_text])
        intent_tokens = self._tokens(intents or [])
        skill_names = {
            self._key(getattr(skill, "name", skill))
            for skill in (skills or [])
            if self._key(getattr(skill, "name", skill))
        }
        persona_name = self._key(getattr(persona, "name", persona))

        result: List[WorkflowMetadata] = []
        for workflow in self.workflows.values():
            name_key = self._key(workflow.name)
            workflow_skills = {self._key(value) for value in workflow.skills}
            workflow_personas = {self._key(value) for value in workflow.personas}

            score = 0.0
            if name_key and name_key in prompt_text:
                score += 200.0

            score += 70.0 * len(skill_names & workflow_skills)
            score += 35.0 * len(intent_tokens & self._tokens(workflow.domains))
            score += 18.0 * len(prompt_tokens & self._tokens(workflow.description))
            if persona_name and persona_name in workflow_personas:
                score += 35.0

            triggers = {
                "build new project": {"new", "project", "scaffold", "start"},
                "add new feature": {"add", "feature", "implement"},
                "debug error": {"debug", "error", "traceback", "crash", "fix"},
                "review existing code": {"review", "pull", "audit", "inspect"},
                "refactor project": {"refactor", "restructure", "split", "cleanup"},
                "generate tests": {"test", "tests", "pytest", "regression"},
                "create system prompt": {"system", "prompt", "assistant", "instructions"},
                "improve existing prompt": {"improve", "refine", "debug", "prompt"},
                "release project": {"release", "version", "publish", "tag"},
                "cross platform readiness": {"windows", "linux", "macos", "cross", "platform"},
            }
            matched = prompt_tokens & triggers.get(name_key, set())
            score += 34.0 * len(matched)

            # Require at least two generic trigger terms for workflows whose
            # tokens could otherwise match unrelated tasks.
            if name_key == "create system prompt" and not (
                "system" in prompt_tokens and "prompt" in prompt_tokens
            ):
                score *= 0.2
            if name_key == "improve existing prompt" and not (
                "prompt" in prompt_tokens
                and prompt_tokens & {"improve", "refine", "debug", "optimize", "fix"}
            ):
                score *= 0.2

            workflow.score = round(score, 4)
            result.append(workflow)

        return sorted(result, key=lambda item: (-item.score, item.name.lower()))

    def select(
        self,
        prompt: str,
        intents: Sequence[str] | None = None,
        skills: Sequence[Any] | None = None,
        persona: Any = None,
    ) -> Optional[WorkflowMetadata]:
        intent_list = [str(value) for value in (intents or []) if str(value)]
        primary = intent_list[0] if intent_list else "general"
        intent_set = set(intent_list)
        lowered = self._key(prompt)
        tokens = self._tokens([lowered])

        preferred: Optional[str] = None

        if (
            "new project" in lowered
            or "from scratch" in lowered
            or ("scaffold" in tokens and "project" in tokens)
        ):
            preferred = "Build New Project"
        elif (
            "add new feature" in lowered
            or ("feature" in tokens and "add" in tokens)
        ):
            preferred = "Add New Feature"
        elif primary == "release" or "release" in tokens:
            preferred = "Release Project"
        elif primary == "compatibility" and (
            "cross platform" in lowered
            or {"windows", "linux", "macos"}.issubset(tokens)
        ):
            preferred = "Cross Platform Readiness"
        elif primary == "refactoring":
            preferred = "Refactor Project"
        elif primary in {"debugging", "error_analysis", "browser_debugging"}:
            preferred = "Debug Error"
        elif primary in {"code_review", "web_security"}:
            preferred = "Review Existing Code"
        elif primary == "testing":
            preferred = "Generate Tests"
        elif primary == "system_prompt":
            preferred = "Create System Prompt"
        elif intent_set & {
            "prompt_refinement", "prompt_debugging", "prompt_optimization",
            "model_adaptation",
        }:
            preferred = "Improve Existing Prompt"
        elif primary == "technical_planning" and "feature" in tokens:
            preferred = "Add New Feature"
        elif primary == "code_generation" and (
            "new project" in lowered
            or "from scratch" in lowered
            or "scaffold" in tokens
        ):
            preferred = "Build New Project"
        elif primary == "code_generation" and (
            "feature" in tokens or "add" in tokens
        ):
            preferred = "Add New Feature"

        if preferred:
            return self.get(preferred)

        # Explicitly naming a workflow should still select it.
        for workflow in self.workflows.values():
            if self._key(workflow.name) in lowered:
                return workflow

        return None

    def get(self, name: str) -> Optional[WorkflowMetadata]:
        return self.workflows.get(self._key(name))

    def all(self) -> List[WorkflowMetadata]:
        return list(self.workflows.values())

    def names(self) -> List[str]:
        return sorted(workflow.name for workflow in self.workflows.values())

    def diagnostics(self) -> Dict[str, Any]:
        return {
            "module_path": str(self.module_path) if self.module_path else None,
            "workflows": len(self.workflows),
            "names": self.names(),
            "errors": list(self.errors),
        }

    def __len__(self) -> int:
        return len(self.workflows)

    def __iter__(self) -> Iterator[WorkflowMetadata]:
        return iter(self.workflows.values())

    def __contains__(self, name: Any) -> bool:
        return self.get(str(name)) is not None

    def __repr__(self) -> str:
        return f"<WorkflowLoader workflows={len(self.workflows)}>"
