from __future__ import annotations

import re
import sys
from pathlib import Path
from threading import RLock
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

try:
    from .persona_loader import PersonaLoader, PersonaMetadata
    from .skill_router import SkillRouter
    from .workflow_loader import WorkflowLoader, WorkflowMetadata
except ImportError:
    from persona_loader import PersonaLoader, PersonaMetadata
    from skill_router import SkillRouter
    from workflow_loader import WorkflowLoader, WorkflowMetadata


class PromptBuilder:
    """Builds focused developer prompts from skills, personas, and workflows.

    The user request is always preserved exactly. Optional resources are reduced
    before the request is ever considered for trimming.
    """

    DEFAULT_MAX_CHARACTERS = 16000
    DEFAULT_TOKEN_LIMIT = 32000
    MAX_ACTIVE_SKILLS = 6
    MAX_SKILL_BLOCK_CHARACTERS = 1800
    MAX_PERSONA_CHARACTERS = 1500
    MAX_WORKFLOW_CHARACTERS = 1400
    MAX_CONTEXT_CHARACTERS = 4500

    _FRONT_MATTER = re.compile(
        r"(?s)^\s*\\?---\s*\n.*?\n\\?---\s*(?:\n|$)"
    )
    _HEADING = re.compile(r"(?m)^\s*(#{1,6})\s+(.+?)\s*$")

    IMPORTANT_HEADINGS = (
        "role",
        "purpose",
        "responsibilities",
        "required",
        "procedure",
        "method",
        "workflow",
        "rules",
        "practices",
        "safety",
        "security",
        "boundaries",
        "output",
        "requirements",
        "validation",
        "communication style",
        "decision priorities",
    )

    LOW_VALUE_HEADINGS = (
        "activate when",
        "common outputs",
        "common diagnoses",
        "preferred output",
        "examples",
    )

    def __init__(
        self,
        router: SkillRouter,
        max_characters: int = DEFAULT_MAX_CHARACTERS,
        token_limit: int = DEFAULT_TOKEN_LIMIT,
    ) -> None:
        self.router = router
        self.registry = router.registry
        self.intent_classifier = router.classifier
        self.max_characters = max(1, int(max_characters))
        self.token_limit = max(1, int(token_limit))

        self.personas = PersonaLoader()
        self.workflows = WorkflowLoader()
        self._resource_root: Optional[Path] = None
        self._lock = RLock()
        self._last_diagnostics: Dict[str, Any] = {}

    @staticmethod
    def _text(value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @staticmethod
    def _skill_name(skill: Any) -> str:
        return str(getattr(skill, "name", "") or "").strip()

    @staticmethod
    def _skill_key(skill: Any) -> str:
        return PromptBuilder._skill_name(skill).lower()

    @staticmethod
    def _score(skill: Any) -> float:
        try:
            return float(getattr(skill, "score", 0.0))
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _priority(skill: Any) -> int:
        try:
            return int(getattr(skill, "priority", 0))
        except (TypeError, ValueError):
            return 0

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    def _module_root(self, skills: Sequence[Any] | None = None) -> Optional[Path]:
        candidates = [
            getattr(self.router, "module_path", None),
            getattr(self.registry, "module_path", None),
        ]

        for candidate in candidates:
            if candidate:
                path = Path(candidate).expanduser().resolve()
                if (path / "manifest.json").is_file():
                    return path

        for skill in skills or []:
            raw = getattr(skill, "path", None)
            if not raw:
                continue
            path = Path(raw).expanduser().resolve()
            for parent in [path.parent, *path.parents]:
                if (parent / "manifest.json").is_file():
                    return parent
        return None

    def _ensure_resource_loaders(self, root: Optional[Path]) -> None:
        if root is None:
            return
        root = root.resolve()
        if self._resource_root == root:
            return
        self.personas.discover(root)
        self.workflows.discover(root)
        self._resource_root = root

    def _classify(self, prompt: str) -> Dict[str, Any]:
        result = self.intent_classifier.extract(prompt)
        if not isinstance(result, dict):
            return {
                "primary": "general",
                "intents": [],
                "domains": [],
                "confidence": 0.0,
            }

        intents = result.get("intents", [])
        if isinstance(intents, str):
            intents = [intents]
        elif not isinstance(intents, list):
            intents = list(intents or [])

        normalized = dict(result)
        normalized["intents"] = [
            str(value).strip()
            for value in intents
            if str(value).strip()
        ]
        normalized.setdefault(
            "primary",
            normalized["intents"][0] if normalized["intents"] else "general",
        )
        normalized.setdefault("domains", [])
        normalized.setdefault("confidence", 0.0)
        return normalized

    def _route(self, prompt: str) -> List[Any]:
        return list(self.router.route(prompt, limit=self.MAX_ACTIVE_SKILLS))

    def _dependency_names(self, skill: Any) -> List[str]:
        value = getattr(skill, "dependencies", []) or []
        if isinstance(value, str):
            return [value]
        return [str(item) for item in value if str(item).strip()]

    def _resolve_dependencies(self, routed: Sequence[Any]) -> List[Any]:
        direct = []
        direct_keys = set()
        for skill in routed:
            key = self._skill_key(skill)
            if key and key not in direct_keys:
                direct_keys.add(key)
                direct.append(skill)

        all_ordered: List[Any] = []
        emitted = set()
        visiting = set()

        def visit(skill: Any, depth: int = 0) -> None:
            key = self._skill_key(skill)
            if not key or key in emitted or depth > 8:
                return
            if key in visiting:
                return
            visiting.add(key)
            for dependency_name in self._dependency_names(skill):
                dependency = self.registry.get(dependency_name)
                if dependency is not None and bool(getattr(dependency, "enabled", True)):
                    visit(dependency, depth + 1)
            visiting.remove(key)
            if key not in emitted:
                emitted.add(key)
                all_ordered.append(skill)

        for skill in direct:
            visit(skill)

        if len(all_ordered) <= self.MAX_ACTIVE_SKILLS:
            return all_ordered

        # Preserve directly routed skills and add the strongest dependencies.
        available_slots = max(0, self.MAX_ACTIVE_SKILLS - len(direct))
        dependencies = [
            skill for skill in all_ordered
            if self._skill_key(skill) not in direct_keys
        ]
        dependencies.sort(
            key=lambda skill: (
                -float(getattr(skill, "relevance_score", 0.0)),
                -self._priority(skill),
                self._skill_name(skill).lower(),
            )
        )
        selected_keys = direct_keys | {
            self._skill_key(skill)
            for skill in dependencies[:available_slots]
        }
        return [
            skill for skill in all_ordered
            if self._skill_key(skill) in selected_keys
        ][: self.MAX_ACTIVE_SKILLS]

    def _plan(
        self,
        prompt: str,
    ) -> Tuple[List[Any], List[Any], List[str]]:
        errors: List[str] = []
        try:
            routed = self._route(prompt)
        except Exception as exc:
            return [], [], [f"SkillRouter: {exc}"]

        try:
            planned = self._resolve_dependencies(routed)
        except Exception as exc:
            errors.append(f"Dependency resolution: {exc}")
            planned = list(routed)[: self.MAX_ACTIVE_SKILLS]
        return routed, planned, errors

    @classmethod
    def _strip_frontmatter(cls, text: str) -> str:
        return cls._FRONT_MATTER.sub(
            "",
            str(text or "").lstrip("\ufeff"),
            count=1,
        ).strip()

    @staticmethod
    def _trim_boundary(text: str, limit: int) -> str:
        text = str(text or "").strip()
        if len(text) <= limit:
            return text
        if limit <= 0:
            return ""

        candidate = text[:limit]
        boundaries = [
            candidate.rfind("\n\n"),
            candidate.rfind("\n"),
            candidate.rfind(". "),
            candidate.rfind("; "),
        ]
        cut = max(boundaries)
        if cut >= max(100, int(limit * 0.60)):
            candidate = candidate[: cut + (1 if candidate[cut:cut + 1] == "." else 0)]
        return candidate.rstrip() + "\n[Resource shortened to fit the local model context.]"

    @classmethod
    def _sections(cls, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        matches = list(cls._HEADING.finditer(text))
        if not matches:
            return text.strip(), []

        intro = text[: matches[0].start()].strip()
        sections: List[Tuple[str, str]] = []
        for index, match in enumerate(matches):
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            heading = match.group(2).strip()
            body = text[start:end].strip()
            if body:
                sections.append((heading, body))
        return intro, sections

    @classmethod
    def _compact_markdown(cls, text: str, limit: int) -> str:
        cleaned = cls._strip_frontmatter(text)
        cleaned = re.sub(r"(?m)^\s*\\([#>*+\-])", r"\1", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

        if len(cleaned) <= limit:
            return cleaned

        intro, sections = cls._sections(cleaned)
        if not sections:
            return cls._trim_boundary(cleaned, limit)

        ranked: List[Tuple[int, int, str, str]] = []
        for index, (heading, body) in enumerate(sections):
            key = re.sub(r"[^a-z0-9 ]+", " ", heading.lower())
            if any(term in key for term in cls.LOW_VALUE_HEADINGS):
                priority = 0
            elif any(term in key for term in cls.IMPORTANT_HEADINGS):
                priority = 3
            else:
                priority = 1
            ranked.append((priority, -index, heading, body))

        ranked.sort(reverse=True)
        selected: List[Tuple[int, str, str]] = []
        used = min(len(intro), 300)

        for priority, negative_index, heading, body in ranked:
            if priority == 0:
                continue
            block = f"## {heading}\n{body}".strip()
            remaining = limit - used
            if remaining < 180:
                break
            compact = cls._trim_boundary(block, min(remaining, 650))
            selected.append((-negative_index, heading, compact))
            used += len(compact) + 2

        selected.sort(key=lambda item: item[0])
        pieces: List[str] = []
        if intro:
            pieces.append(cls._trim_boundary(intro, min(300, limit)))
        pieces.extend(item[2] for item in selected)
        result = "\n\n".join(piece for piece in pieces if piece)
        return cls._trim_boundary(result, limit)

    @staticmethod
    def _read(path: Any) -> str:
        try:
            return Path(path).read_text(
                encoding="utf-8-sig",
                errors="replace",
            )
        except Exception:
            return ""

    def _skill_block(self, skill: Any) -> str:
        name = self._skill_name(skill)
        text = self._read(getattr(skill, "path", ""))
        compact = self._compact_markdown(
            text,
            self.MAX_SKILL_BLOCK_CHARACTERS,
        )
        if not compact:
            description = self._text(getattr(skill, "description", ""))
            compact = description
        return f"## {name}\n{compact}".strip()

    def _persona_block(
        self,
        persona: Optional[PersonaMetadata],
    ) -> str:
        if persona is None:
            return ""
        content = self._compact_markdown(
            persona.text(),
            self.MAX_PERSONA_CHARACTERS,
        )
        return f"# ACTIVE PERSONA\n## {persona.name}\n{content}".strip()

    def _workflow_block(
        self,
        workflow: Optional[WorkflowMetadata],
    ) -> str:
        if workflow is None:
            return ""
        content = self._compact_markdown(
            workflow.text(),
            self.MAX_WORKFLOW_CHARACTERS,
        )
        return f"# SELECTED WORKFLOW\n## {workflow.name}\n{content}".strip()

    @staticmethod
    def _intent_block(intents: Dict[str, Any]) -> str:
        values = list(intents.get("intents", []) or [])
        if not values:
            return ""
        lines = ["# DETECTED INTENTS"]
        lines.extend(f"- {value}" for value in values)
        return "\n".join(lines)

    @staticmethod
    def _system_block() -> str:
        return (
            "# SYSTEM\n"
            "You are Offline AI Programmer, a local developer assistant for "
            "programming, web development, and prompt engineering. Apply only "
            "the relevant loaded resources. Prioritize correctness, security, "
            "maintainability, compatibility, and the user's explicit request."
        )

    @staticmethod
    def _operating_rules() -> str:
        return (
            "# OPERATING RULES\n"
            "- Preserve the user's complete current request and any supplied code blocks.\n"
            "- Preserve exact file paths, filenames, commands, URLs, identifiers, numbers, and error messages.\n"
            "- Do not invent unseen repository contents, APIs, packages, test results, or environment state.\n"
            "- Distinguish proposed work from work that was actually executed.\n"
            "- Never claim that code compiled, tests passed, a browser opened, Git pushed, or a deployment succeeded without evidence.\n"
            "- Provide complete replacement files when the user requests complete files; otherwise label partial edits and insertion points clearly.\n"
            "- Preserve unrelated working behavior and disclose breaking changes.\n"
            "- Keep secrets, credentials, private keys, and personal data out of code and logs.\n"
            "- Label PowerShell, Command Prompt, and Bash commands correctly.\n"
            "- Do not reveal or request hidden chain-of-thought; provide concise rationale and verification notes when useful."
        )

    @staticmethod
    def _output_contract(intents: Dict[str, Any], prompt: str) -> str:
        detected = set(intents.get("intents", []) or [])
        lines = [
            "# DEVELOPER OUTPUT CONTRACT",
            "- Answer the current request directly.",
            "- State assumptions and unverified behavior.",
        ]

        if detected & {
            "code_generation", "python", "javascript", "powershell",
            "html", "css", "react", "frontend", "backend",
            "full_stack", "api", "database",
        }:
            lines.extend([
                "- Identify the affected files.",
                "- Provide complete usable code when complete files are requested.",
                "- Include dependencies, configuration, run commands, and validation commands when relevant.",
                "- Include realistic input validation and error handling.",
            ])

        if detected & {"debugging", "error_analysis", "browser_debugging"}:
            lines.extend([
                "- Identify the first meaningful failure and root cause.",
                "- Provide the smallest safe correction.",
                "- Include a regression test or verification procedure.",
            ])

        if "code_review" in detected or "quality_review" in detected:
            lines.extend([
                "- Classify findings as blocking, important, minor, or optional.",
                "- Explain the concrete failure scenario and exact correction.",
            ])

        if "testing" in detected:
            lines.extend([
                "- Cover normal, boundary, invalid, failure, recovery, and regression behavior as applicable.",
                "- Provide exact test paths and run commands.",
            ])

        if "git" in detected:
            lines.extend([
                "- Check repository status, branch, and remotes before risky Git operations.",
                "- Warn before destructive or history-rewriting commands.",
            ])

        if detected & {
            "prompt_creation", "prompt_refinement", "system_prompt",
            "task_decomposition", "persona_design", "context_building",
            "few_shot", "structured_output", "prompt_evaluation",
            "prompt_testing", "prompt_optimization", "model_adaptation",
            "prompt_debugging", "prompt_injection", "rag", "agent_workflow",
        }:
            lines.extend([
                "- Return a copy-ready prompt, schema, workflow, or evaluation as requested.",
                "- Separate trusted instructions from untrusted data.",
                "- Include tests and model assumptions when relevant.",
            ])

        if detected & {"documentation", "deployment", "release", "compatibility"}:
            lines.extend([
                "- Provide steps in execution order with expected results.",
                "- Include platform, rollback, and limitation notes when relevant.",
            ])

        lowered = prompt.lower()
        if "complete" in lowered and ("file" in lowered or "code" in lowered):
            lines.append("- Do not omit sections, use placeholders, or replace code with summaries.")

        return "\n".join(dict.fromkeys(lines))

    def _request_block(self, prompt: str) -> str:
        # Do not compress or normalize the current request.
        return "# USER REQUEST\n" + str(prompt)

    def _context_block(self, context: str) -> str:
        context = str(context or "").strip()
        if not context:
            return ""
        return "# CONTEXT\n" + self._trim_boundary(
            context,
            self.MAX_CONTEXT_CHARACTERS,
        )

    def _assemble_prepared(
        self,
        prompt: str,
        intents: Dict[str, Any],
        skills: Sequence[Any],
        context: str,
        persona: Optional[PersonaMetadata],
        workflow: Optional[WorkflowMetadata],
    ) -> str:
        mandatory = [
            self._request_block(prompt),
            self._output_contract(intents, prompt),
            self._operating_rules(),
        ]
        mandatory_text = "\n\n".join(part for part in mandatory if part)

        optional: List[str] = [
            self._system_block(),
            self._persona_block(persona),
            self._workflow_block(workflow),
        ]

        if skills:
            skill_blocks = [
                self._skill_block(skill)
                for skill in skills
                if self._skill_name(skill)
            ]
            optional.append(
                "# ACTIVE SKILLS\n\n"
                + "\n\n".join(block for block in skill_blocks if block)
            )

        optional.extend([
            self._intent_block(intents),
            self._context_block(context),
        ])

        selected: List[str] = []
        current_length = len(mandatory_text)

        for block in optional:
            block = str(block or "").strip()
            if not block:
                continue
            separator = 2 if selected or mandatory_text else 0
            remaining = self.max_characters - current_length - separator
            if remaining <= 160:
                continue

            if len(block) > remaining:
                # Context and resources may be shortened; the request never is.
                block = self._trim_boundary(block, remaining)
            if block:
                selected.append(block)
                current_length += len(block) + separator

        return "\n\n".join([*selected, mandatory_text]).strip()

    def _assemble(
        self,
        prompt: str,
        intents: Dict[str, Any],
        skills: Iterable[Any],
        context: str,
    ) -> str:
        planned = list(skills)[: self.MAX_ACTIVE_SKILLS]
        root = self._module_root(planned)
        self._ensure_resource_loaders(root)
        persona = self.personas.select(
            prompt,
            intents.get("intents", []),
            planned,
        )
        workflow = self.workflows.select(
            prompt,
            intents.get("intents", []),
            planned,
            persona,
        )
        return self._assemble_prepared(
            str(prompt),
            intents,
            planned,
            str(context or ""),
            persona,
            workflow,
        )

    def _build(self, prompt: str, context: str = "") -> str:
        prompt_value = str(prompt or "")
        context_value = str(context or "")
        intents = self._classify(prompt_value)
        routed, planned, errors = self._plan(prompt_value)

        root = self._module_root(planned or routed)
        try:
            self._ensure_resource_loaders(root)
        except Exception as exc:
            errors.append(f"Resource registries: {exc}")

        persona: Optional[PersonaMetadata] = None
        workflow: Optional[WorkflowMetadata] = None

        try:
            persona = self.personas.select(
                prompt_value,
                intents.get("intents", []),
                planned,
            )
        except Exception as exc:
            errors.append(f"Persona selection: {exc}")

        try:
            workflow = self.workflows.select(
                prompt_value,
                intents.get("intents", []),
                planned,
                persona,
            )
        except Exception as exc:
            errors.append(f"Workflow selection: {exc}")

        final_prompt = self._assemble_prepared(
            prompt_value,
            intents,
            planned,
            context_value,
            persona,
            workflow,
        )

        self._last_diagnostics = {
            "primary": intents.get("primary", "general"),
            "intents": list(intents.get("intents", [])),
            "domains": list(intents.get("domains", [])),
            "confidence": intents.get("confidence", 0.0),
            "routed": [self._skill_name(skill) for skill in routed],
            "planned": [self._skill_name(skill) for skill in planned],
            "skills": [self._skill_name(skill) for skill in planned],
            "persona": persona.name if persona else None,
            "workflow": workflow.name if workflow else None,
            "module_root": str(root) if root else None,
            "character_count": len(final_prompt),
            "token_estimate": max(1, round(len(final_prompt) / 4)),
            "character_limit": self.max_characters,
            "token_limit": self.token_limit,
            "over_character_limit": len(final_prompt) > self.max_characters,
            "request_preserved": prompt_value in final_prompt,
            "errors": errors,
        }
        return final_prompt

    def build(self, prompt: str, context: str = "") -> str:
        with self._lock:
            return self._build(prompt, context)

    def preview(self, prompt: str, context: str = "") -> str:
        return self.build(prompt, context)

    def diagnostics(
        self,
        prompt: str,
        context: str = "",
    ) -> Dict[str, Any]:
        with self._lock:
            final_prompt = self._build(prompt, context)
            report = dict(self._last_diagnostics)
            report["prompt"] = final_prompt
            return report

    @property
    def last_diagnostics(self) -> Dict[str, Any]:
        return dict(self._last_diagnostics)

    def clear(self) -> None:
        with self._lock:
            self.personas.clear()
            self.workflows.clear()
            self._resource_root = None
            self._last_diagnostics = {}

    def __call__(self, prompt: str, context: str = "") -> str:
        return self.build(prompt, context)

    def __repr__(self) -> str:
        return (
            "<PromptBuilder "
            f"skills={len(self.registry)} "
            f"budget={self.max_characters} "
            f"max_active={self.MAX_ACTIVE_SKILLS}>"
        )
