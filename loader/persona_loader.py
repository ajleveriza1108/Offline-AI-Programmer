from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence


@dataclass
class PersonaMetadata:
    name: str
    path: Path
    description: str = ""
    priority: int = 50
    enabled: bool = True
    domains: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict, repr=False)

    def text(self) -> str:
        try:
            content = self.path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return ""
        return PersonaLoader.strip_frontmatter(content)


class PersonaLoader:
    """Loads and selects filesystem-defined developer personas."""

    _FRONT_MATTER = re.compile(r"(?s)^\s*---\s*\n.*?\n---\s*(?:\n|$)")

    def __init__(self, module_path: str | Path | None = None) -> None:
        self.module_path: Optional[Path] = None
        self.personas: Dict[str, PersonaMetadata] = {}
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

    @classmethod
    def strip_frontmatter(cls, text: str) -> str:
        return cls._FRONT_MATTER.sub("", str(text or "").lstrip("\ufeff"), count=1).strip()

    @staticmethod
    def _read_object(path: Path) -> Dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def clear(self) -> None:
        self.personas.clear()
        self.errors.clear()

    def _error(self, stage: str, path: Path, error: Any) -> None:
        self.errors.append({"stage": stage, "path": str(path), "error": str(error)})

    def discover(self, module_path: str | Path) -> "PersonaLoader":
        self.clear()
        root = Path(module_path).expanduser().resolve()
        self.module_path = root

        registry_path = root / "personas.json"
        configured: List[Dict[str, Any]] = []

        if registry_path.is_file():
            try:
                data = self._read_object(registry_path)
                raw = data.get("personas", [])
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

        folder = root / "Personas"
        if folder.is_dir():
            for path in sorted(folder.rglob("*.persona.md")):
                if str(path.resolve()).lower() not in seen_paths:
                    self._register(path.resolve(), {})

        return self

    initialize = discover
    load = discover

    def _register(self, path: Path, entry: Dict[str, Any]) -> None:
        if not path.is_file():
            self._error("missing", path, "Persona file not found.")
            return

        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except Exception as exc:
            self._error("read", path, exc)
            return

        metadata = self._parse_frontmatter(text)
        merged = {**metadata, **entry}

        name = str(merged.get("name") or path.name.replace(".persona.md", "")).strip()
        if not name:
            self._error("metadata", path, "Persona name is empty.")
            return

        try:
            priority = int(merged.get("priority", 50))
        except (TypeError, ValueError):
            priority = 50

        enabled_value = merged.get("enabled", True)
        enabled = enabled_value if isinstance(enabled_value, bool) else str(enabled_value).strip().lower() not in {
            "0", "false", "no", "off", "disabled"
        }

        persona = PersonaMetadata(
            name=name,
            path=path,
            description=str(merged.get("description") or "").strip(),
            priority=priority,
            enabled=enabled,
            domains=self._list(merged.get("domains")),
            skills=self._list(merged.get("skills")),
            tags=self._list(merged.get("tags")),
            metadata=dict(merged),
        )
        self.personas[self._key(name)] = persona

    @staticmethod
    def _parse_frontmatter(text: str) -> Dict[str, str]:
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

    @classmethod
    def _tokens(cls, values: Iterable[Any]) -> set[str]:
        tokens: set[str] = set()
        for value in values:
            normalized = cls._key(value)
            tokens.update(re.findall(r"[a-z0-9+#.]+", normalized))
        return tokens

    def rank(
        self,
        prompt: str,
        intents: Sequence[str] | None = None,
        skills: Sequence[Any] | None = None,
    ) -> List[PersonaMetadata]:
        prompt_text = self._key(prompt)
        prompt_tokens = self._tokens([prompt_text])
        intent_tokens = self._tokens(intents or [])
        skill_names = {
            self._key(getattr(skill, "name", skill))
            for skill in (skills or [])
            if self._key(getattr(skill, "name", skill))
        }

        result: List[PersonaMetadata] = []
        for persona in self.personas.values():
            if not persona.enabled:
                continue

            name_key = self._key(persona.name)
            domains = {self._key(value) for value in persona.domains}
            tags = {self._key(value) for value in persona.tags}
            supported_skills = {self._key(value) for value in persona.skills}

            score = 0.0
            if name_key and name_key in prompt_text:
                score += 180.0

            score += 85.0 * len(skill_names & supported_skills)
            score += 42.0 * len(intent_tokens & self._tokens(persona.domains))
            score += 35.0 * len(intent_tokens & self._tokens(persona.tags))
            score += 24.0 * len(prompt_tokens & self._tokens(persona.tags))
            score += 18.0 * len(prompt_tokens & self._tokens(persona.domains))
            score += min(15.0, max(0, persona.priority) / 10.0)

            # Domain-specific hints improve selection without being required.
            hints = {
                "python developer": {"python", "pytest", "pip", "pathlib"},
                "frontend developer": {"react", "jsx", "html", "css", "browser", "frontend"},
                "full stack developer": {"full", "stack", "backend", "api", "database"},
                "security engineer": {"security", "xss", "csrf", "injection", "authorization"},
                "quality assurance engineer": {"test", "testing", "regression", "coverage", "qa"},
                "prompt engineer": {"prompt", "rag", "agent", "context", "persona"},
                "technical writer": {"readme", "documentation", "manual", "guide", "changelog"},
                "programming tutor": {"explain", "teach", "learn", "beginner", "line"},
                "senior software engineer": {"architecture", "project", "refactor", "review", "design"},
            }
            score += 30.0 * len(prompt_tokens & hints.get(name_key, set()))

            persona.score = round(score, 4)
            result.append(persona)

        return sorted(
            result,
            key=lambda item: (-item.score, -item.priority, item.name.lower()),
        )

    def select(
        self,
        prompt: str,
        intents: Sequence[str] | None = None,
        skills: Sequence[Any] | None = None,
    ) -> Optional[PersonaMetadata]:
        intent_list = [str(value) for value in (intents or []) if str(value)]
        primary = intent_list[0] if intent_list else "general"
        lowered = self._key(prompt)

        preferred: Optional[str] = None
        intent_set = set(intent_list)

        frontend_intents = {
            "html", "css", "react", "frontend", "browser_debugging",
            "responsive_design", "accessibility",
        }
        full_stack_intents = {
            "backend", "full_stack", "api", "database", "deployment",
        }
        prompt_intents = {
            "prompt_creation", "prompt_refinement", "system_prompt",
            "task_decomposition", "persona_design", "context_building",
            "few_shot", "structured_output", "prompt_evaluation",
            "prompt_testing", "prompt_optimization", "model_adaptation",
            "prompt_debugging", "rag", "agent_workflow",
        }

        if primary == "documentation":
            preferred = "Technical Writer"
        elif primary == "code_explanation" or any(
            term in lowered for term in ("teach me", "beginner", "line by line")
        ):
            preferred = "Programming Tutor"
        elif (
            "python" in intent_set
            and (
                primary == "python"
                or "new project" in lowered
                or "from scratch" in lowered
            )
        ):
            preferred = "Python Developer"
        elif primary in {"web_security", "prompt_injection"} or (
            "security" in lowered
            and any(term in lowered for term in ("review", "secure", "audit"))
        ):
            preferred = "Security Engineer"
        elif primary == "testing":
            preferred = "Quality Assurance Engineer"
        elif primary in frontend_intents or (
            primary == "javascript" and intent_set & frontend_intents
        ):
            preferred = "Frontend Developer"
        elif primary in full_stack_intents:
            preferred = "Full Stack Developer"
        elif intent_set & prompt_intents:
            preferred = "Prompt Engineer"
        elif primary in {
            "javascript", "powershell", "git", "code_generation",
            "debugging", "error_analysis", "code_review", "refactoring",
            "quality_review", "revision", "architecture",
            "technical_planning", "requirements_analysis", "file_structure",
            "dependency_management", "compatibility",
        }:
            preferred = "Senior Software Engineer"
        elif intent_set & full_stack_intents:
            preferred = "Full Stack Developer"
        elif intent_set & frontend_intents:
            preferred = "Frontend Developer"
        else:
            preferred = "Senior Software Engineer"

        selected = self.get(preferred)
        if selected is not None and selected.enabled:
            return selected

        ranked = self.rank(prompt, intents, skills)
        return ranked[0] if ranked else None

    def get(self, name: str) -> Optional[PersonaMetadata]:
        return self.personas.get(self._key(name))

    def all(self) -> List[PersonaMetadata]:
        return list(self.personas.values())

    def names(self) -> List[str]:
        return sorted(persona.name for persona in self.personas.values())

    def diagnostics(self) -> Dict[str, Any]:
        return {
            "module_path": str(self.module_path) if self.module_path else None,
            "personas": len(self.personas),
            "enabled": len([p for p in self.personas.values() if p.enabled]),
            "names": self.names(),
            "errors": list(self.errors),
        }

    def __len__(self) -> int:
        return len(self.personas)

    def __iter__(self) -> Iterator[PersonaMetadata]:
        return iter(self.personas.values())

    def __contains__(self, name: Any) -> bool:
        return self.get(str(name)) is not None

    def __repr__(self) -> str:
        return f"<PersonaLoader personas={len(self.personas)}>"
