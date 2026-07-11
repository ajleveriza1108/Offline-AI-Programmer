from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from threading import RLock
from typing import Any, Dict, Optional

if __package__:
    from .prompt_builder import PromptBuilder
    from .profiler import Profiler
    from .quality_pipeline import QualityPipeline
    from .runtime_optimizer import RuntimeOptimizer
    from .skill_dependency import SkillDependency
    from .skill_router import SkillRouter
else:
    from prompt_builder import PromptBuilder
    from profiler import Profiler
    from quality_pipeline import QualityPipeline
    from runtime_optimizer import RuntimeOptimizer
    from skill_dependency import SkillDependency
    from skill_router import SkillRouter


class Runtime:
    """Module-scoped orchestrator for discovery, routing, and prompt assembly."""

    DEFAULT_CHARACTER_LIMIT = 12000
    DEFAULT_TOKEN_LIMIT = 32000

    def __init__(
        self,
        root: str | Path | None = None,
        max_characters: int = DEFAULT_CHARACTER_LIMIT,
        token_limit: int = DEFAULT_TOKEN_LIMIT,
    ) -> None:
        self.max_characters = max(1, int(max_characters))
        self.token_limit = max(1, int(token_limit))
        self._lock = RLock()

        self.root: Optional[Path] = None
        self.skills_path: Optional[Path] = None
        self.personas_path: Optional[Path] = None
        self.templates_path: Optional[Path] = None
        self.context_path: Optional[Path] = None

        self.router = SkillRouter()
        self.classifier = self.router.classifier
        self.dependency: Optional[SkillDependency] = None
        self.builder: Optional[PromptBuilder] = None
        self.optimizer = RuntimeOptimizer(self.max_characters)
        self.pipeline = QualityPipeline(
            limit=self.max_characters,
            token_limit=self.token_limit,
        )
        self.profiler = Profiler()
        self.ready = False
        self._last_prompt = ""
        self._last_diagnostics: Dict[str, Any] = {}
        self._last_input_diagnostics: Dict[str, Any] = {}

        if root is not None:
            self._set_root(root)

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    @staticmethod
    def _path(value: str | Path) -> Path:
        path = Path(value).expanduser()
        if path.is_file():
            path = path.parent
        return path.resolve()

    @classmethod
    def _coerce_request_text(cls, value: Any) -> str:
        """Extract user-visible text from strings or multimodal message parts."""
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        if isinstance(value, dict):
            for key in ("content", "text", "prompt", "input_text"):
                if key in value:
                    return cls._coerce_request_text(value.get(key))
            return ""
        if isinstance(value, (list, tuple)):
            parts = []
            for item in value:
                if isinstance(item, dict):
                    item_type = str(item.get("type", "")).lower()
                    if item_type and item_type not in {"text", "input_text"}:
                        continue
                text = cls._coerce_request_text(item)
                if text:
                    parts.append(text)
            return "\n".join(parts)
        return str(value)

    def _prepare_request(self, value: Any) -> tuple[str, Dict[str, Any]]:
        raw = self._coerce_request_text(value)
        normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
        normalized = "".join(
            char for char in normalized
            if char in "\n\t" or ord(char) >= 32
        ).strip()

        isolated = False
        if self.builder is not None:
            sanitizer = getattr(self.builder, "_sanitize_request", None)
            if callable(sanitizer):
                normalized, isolated = sanitizer(normalized)

        paragraphs = [
            block.strip()
            for block in re.split(r"\n[ \t]*\n+", normalized)
            if block.strip()
        ]
        warnings = []
        if not normalized:
            warnings.append("empty_request")
        if isolated:
            warnings.append("generated_prompt_wrapper_removed")
        if "# ACTIVE SKILLS" in normalized or "# OPERATING RULES" in normalized:
            warnings.append("embedded_internal_prompt_markers")
        if len(paragraphs) > 1 and re.search(r"(?i)\bproofread this sentence\b", normalized):
            warnings.append("multiple_content_blocks_in_sentence_proofread_request")

        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        report = {
            "raw_type": type(value).__name__,
            "raw_characters": len(raw),
            "normalized_characters": len(normalized),
            "lines": len(normalized.splitlines()),
            "paragraphs": len(paragraphs),
            "sha256": digest,
            "generated_prompt_unwrapped": isolated,
            "warnings": warnings,
        }
        return normalized, report

    def _locate_module_root(self, value: str | Path) -> Path:
        path = self._path(value)
        if (path / "manifest.json").is_file():
            return path
        if path.name.lower() == "skills" and (path.parent / "manifest.json").is_file():
            return path.parent

        skills_root = path / "Skills"
        if skills_root.is_dir():
            modules = sorted(
                child for child in skills_root.iterdir()
                if child.is_dir() and (child / "manifest.json").is_file()
            )
            enabled = []
            for module in modules:
                try:
                    manifest = json.loads(
                        (module / "manifest.json").read_text(encoding="utf-8-sig")
                    )
                except Exception:
                    continue
                if manifest.get("enabled", True):
                    enabled.append(module)
            if len(enabled) == 1:
                return enabled[0].resolve()
            if len(enabled) > 1:
                raise ValueError(
                    "Runtime requires a module path when multiple enabled modules exist: "
                    + ", ".join(module.name for module in enabled)
                )

        raise FileNotFoundError(
            f"Could not locate a module manifest from runtime root: {path}"
        )

    def _set_root(self, root: str | Path) -> None:
        module_root = self._locate_module_root(root)
        self.root = module_root
        self.skills_path = module_root / "Skills"
        self.personas_path = module_root / "Personas"
        self.templates_path = module_root / "Templates"
        self.context_path = module_root / "Context"

    def initialize(self, root: str | Path | None = None) -> "Runtime":
        with self._lock:
            if root is not None:
                self._set_root(root)
            if self.root is None:
                self._set_root(Path.cwd())

            self._log()
            self._log("========== RUNTIME INITIALIZE ==========")
            self._log("Module:", self.root)
            self._log("Skills:", self.skills_path)

            self.ready = False
            self.router.reset()
            self.router.initialize(self.root)
            self.dependency = SkillDependency(self.router.registry)
            self.builder = PromptBuilder(
                self.router,
                max_characters=self.max_characters,
                token_limit=self.token_limit,
            )
            self.profiler.reset()
            self.pipeline.reset() if hasattr(self.pipeline, "reset") else None
            self.ready = True

            stats = self.router.registry.statistics()
            self._log("Skill files:", stats.get("files_found", len(self.router.registry)))
            self._log("Registered:", len(self.router.registry))
            self._log("Enabled:", stats.get("enabled", len(self.router.registry)))
            self._log("========================================")
            self._log()
            return self

    def check_ready(self) -> None:
        if not self.ready or self.builder is None or self.dependency is None:
            raise RuntimeError("Runtime not initialized.")

    def classify(self, prompt: Any) -> Dict[str, Any]:
        self.check_ready()
        request, _ = self._prepare_request(prompt)
        return self.classifier.extract(request)

    def route(self, prompt: Any, limit: Optional[int] = None):
        self.check_ready()
        request, _ = self._prepare_request(prompt)
        return self.router.route(request, limit=limit)

    def resolve(self, prompt: str, limit: Optional[int] = None):
        self.check_ready()
        return self.dependency.resolve_all(self.route(prompt, limit=limit))

    def _finalize_prompt(self, prompt: str) -> str:
        process = getattr(self.pipeline, "process", None)
        if callable(process):
            return str(process(prompt))
        return str(self.optimizer.optimize(prompt))

    def build(self, prompt: Any, context: str = "") -> str:
        with self._lock:
            self.check_ready()
            request, input_report = self._prepare_request(prompt)
            self._last_input_diagnostics = input_report

            self.profiler.start("prompt_builder")
            assembled = self.builder.build(request, str(context or ""))
            self.profiler.stop("prompt_builder")

            self.profiler.start("prompt_finalizer")
            final_prompt = self._finalize_prompt(assembled)
            self.profiler.stop("prompt_finalizer")

            self._last_prompt = final_prompt
            return final_prompt

    def _builder_report(self) -> Dict[str, Any]:
        if self.builder is None:
            return {}
        report = getattr(self.builder, "_last_diagnostics", {})
        return dict(report) if isinstance(report, dict) else {}

    def _diagnostic_report(
        self,
        prompt: str,
        context: str,
        final_prompt: str,
        quality: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        builder = self._builder_report()
        request, computed_input = self._prepare_request(prompt)
        input_report = self._last_input_diagnostics or computed_input
        intent = self.classifier.extract(request)
        quality_report = quality or self.pipeline.validate(final_prompt)
        return {
            "module": {
                "path": str(self.root) if self.root else None,
                "skills_path": str(self.skills_path) if self.skills_path else None,
            },
            "intent": intent,
            "input": dict(input_report),
            "routed_skills": list(builder.get("routed_skills", [])),
            "selection_reasons": list(builder.get("selection_reasons", [])),
            "rejected_candidates": list(builder.get("rejected_candidates", [])),
            "task_output_contract": builder.get("task_output_contract", ""),
            "translation_target": builder.get("translation_target", ""),
            "requested_email_count": builder.get("requested_email_count"),
            "skills": list(builder.get("skills", [])),
            "included_skills": list(builder.get("included_skills", [])),
            "omitted_skills": list(builder.get("omitted_skills", [])),
            "resources": list(builder.get("resources", [])),
            "resource_count": builder.get("resource_count", 0),
            "registry": self.router.registry.statistics(),
            "categories": self.router.categories,
            "actions": self.router.actions,
            "tags": self.router.tags,
            "builder": builder,
            "quality": quality_report,
            "context_length": len(str(context or "")),
            "prompt_length": len(final_prompt),
            "profile": self.profiler.diagnostics(),
        }

    def diagnostics(self, prompt: str, context: str = "") -> Dict[str, Any]:
        with self._lock:
            self.profiler.reset()
            final_prompt = self.build(prompt, context)
            quality = self.pipeline.validate(final_prompt)
            report = self._diagnostic_report(
                prompt, context, final_prompt, quality=quality
            )
            report["prompt"] = final_prompt
            self._last_diagnostics = report
            return report

    def execute(self, prompt: str, context: str = "") -> Dict[str, Any]:
        with self._lock:
            self.check_ready()
            self.profiler.reset()
            self.profiler.start("runtime")
            try:
                final_prompt = self.build(prompt, context)
                self.profiler.start("quality_validation")
                quality = self.pipeline.validate(final_prompt)
                self.profiler.stop("quality_validation")
                result = {
                    "success": bool(quality.get("valid", True)),
                    "prompt": final_prompt,
                    "quality": quality,
                }
                result["diagnostics"] = self._diagnostic_report(
                    prompt, context, final_prompt, quality=quality
                )
                return result
            except Exception as ex:
                self._log(f"[Runtime] Execution failed: {ex}")
                return {
                    "success": False,
                    "prompt": "",
                    "quality": {"valid": False, "issues": [str(ex)]},
                    "diagnostics": {
                        "module": str(self.root) if self.root else None,
                        "error": str(ex),
                        "type": ex.__class__.__name__,
                    },
                }
            finally:
                self.profiler.stop("runtime")
                if "result" in locals():
                    result["profile"] = self.profiler.diagnostics()
                    self._last_diagnostics = dict(result["diagnostics"])

    def create_prompt(
        self,
        module_path: str | Path,
        prompt: str,
        context: str = "",
    ) -> str:
        requested_root = self._locate_module_root(module_path)
        if not self.ready or self.root != requested_root:
            self.initialize(requested_root)
        return self.build(prompt, context)

    def statistics(self) -> Dict[str, Any]:
        self.check_ready()
        return {
            "ready": self.ready,
            "module": str(self.root),
            "skills": len(self.router.registry),
            "registry": self.router.registry.statistics(),
            "categories": len(self.router.categories),
            "actions": len(self.router.actions),
            "tags": len(self.router.tags),
            "last_prompt_length": len(self._last_prompt),
            "last_input": dict(self._last_input_diagnostics),
            "profile": self.profiler.diagnostics(),
        }

    def reload(self) -> "Runtime":
        with self._lock:
            if self.root is None:
                raise RuntimeError("Runtime has no module root to reload.")
            root = self.root
            self.close()
            return self.initialize(root)

    def close(self) -> None:
        with self._lock:
            if self.builder is not None and hasattr(self.builder, "clear"):
                self.builder.clear()
            self.router.reset()
            self.profiler.reset()
            if hasattr(self.pipeline, "reset"):
                self.pipeline.reset()
            self.builder = None
            self.dependency = None
            self.ready = False
            self._last_prompt = ""
            self._last_diagnostics = {}
            self._last_input_diagnostics = {}

    def export_diagnostics(self, output_file: str | Path) -> Path:
        self.check_ready()
        path = Path(output_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = self._last_diagnostics or self.statistics()
        path.write_text(
            json.dumps(payload, indent=4, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        return path

    def available_skills(self):
        self.check_ready()
        return self.router.registry.names()

    def available_categories(self):
        self.check_ready()
        return self.router.categories

    def available_actions(self):
        self.check_ready()
        return self.router.actions

    def available_tags(self):
        self.check_ready()
        return self.router.tags

    def __call__(self, prompt: str, context: str = "") -> Dict[str, Any]:
        return self.execute(prompt, context)

    @property
    def skill_count(self) -> int:
        return len(self.router.registry) if self.ready else 0

    @property
    def initialized(self) -> bool:
        return self.ready

    @property
    def registry(self):
        return self.router.registry

    @property
    def skills(self):
        return self.router.skills

    @property
    def categories(self):
        return self.router.categories

    @property
    def actions(self):
        return self.router.actions

    @property
    def tags(self):
        return self.router.tags

    def __len__(self) -> int:
        return self.skill_count

    def __repr__(self) -> str:
        return f"<Runtime skills={len(self)} ready={self.ready}>"
