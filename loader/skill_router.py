from __future__ import annotations

import os
import sys
from pathlib import Path
from threading import RLock
from typing import Any, Dict, Iterator, List, Optional

try:
    from .intent_classifier import IntentClassifier
    from .skill_ranker import SkillRanker
    from .skill_registry import SkillRegistry
except ImportError:
    from intent_classifier import IntentClassifier
    from skill_ranker import SkillRanker
    from skill_registry import SkillRegistry


class SkillRouter:
    """Routes a request to a focused set of dynamically discovered skills."""

    DEFAULT_LIMIT = 4

    def __init__(
        self,
        registry: Optional[SkillRegistry] = None,
        classifier: Optional[IntentClassifier] = None,
        ranker: Optional[SkillRanker] = None,
        verbose: Optional[bool] = None,
    ) -> None:
        self.registry = registry or SkillRegistry()
        self.classifier = classifier or IntentClassifier()
        self.ranker = ranker or SkillRanker(max_selected=self.DEFAULT_LIMIT)
        self._ready = False
        self._module_path: Optional[Path] = None
        self._lock = RLock()
        self._last_diagnostics: Dict[str, Any] = {}

        if verbose is None:
            raw = os.environ.get("OFFLINE_AI_ROUTER_DEBUG", "")
            verbose = raw.strip().lower() in {"1", "true", "yes", "on"}
        self.verbose = bool(verbose)

    def _log(self, *args: Any) -> None:
        if self.verbose:
            print(*args, file=sys.stderr, flush=True)

    @staticmethod
    def _path(value: str | Path) -> Path:
        return Path(value).expanduser().resolve()

    def initialize(self, module_path: str | Path) -> "SkillRouter":
        with self._lock:
            root = self._path(module_path)
            if not root.is_dir():
                raise FileNotFoundError(f"Skill module folder not found: {root}")
            if not (root / "manifest.json").is_file():
                raise FileNotFoundError(f"Skill module manifest not found: {root / 'manifest.json'}")

            config_path = root / "routing_config.json"
            load_config = getattr(self.classifier, "load_config", None)
            if callable(load_config) and config_path.is_file():
                load_config(config_path)

            self.registry.discover(root)
            self._module_path = root
            self._ready = True
            self._last_diagnostics = {}
            return self

    def route(self, prompt: Any, limit: Optional[int] = None) -> List[Any]:
        with self._lock:
            if not self._ready:
                raise RuntimeError("SkillRouter not initialized.")

            requested_limit = self.DEFAULT_LIMIT if limit is None else max(0, int(limit))
            if requested_limit == 0:
                return []

            intent_data = self.classifier.extract(prompt)
            ranked = list(
                self.ranker(
                    self.registry,
                    str(prompt or ""),
                    intent_data.get("intents", []),
                    limit=requested_limit,
                )
            )
            selected = [
                skill for skill in ranked
                if bool(getattr(skill, "enabled", True))
            ][:requested_limit]

            self._last_diagnostics = {
                "primary": intent_data.get("primary", "general"),
                "intents": list(intent_data.get("intents", [])),
                "domains": list(intent_data.get("domains", [])),
                "confidence": intent_data.get("confidence", 0.0),
                "skills": [
                    {
                        "name": str(getattr(skill, "name", "")),
                        "score": float(getattr(skill, "score", 0.0)),
                        "relevance_score": float(
                            getattr(skill, "relevance_score", 0.0)
                        ),
                        "priority": int(getattr(skill, "priority", 0)),
                        "dependencies": list(
                            getattr(skill, "dependencies", []) or []
                        ),
                    }
                    for skill in selected
                ],
            }

            self._log("========== SKILL ROUTER ==========")
            self._log("Primary:", self._last_diagnostics["primary"])
            self._log("Detected:", ", ".join(self._last_diagnostics["intents"]))
            for skill in selected:
                self._log(
                    f"{float(getattr(skill, 'score', 0.0)):>8.2f}",
                    getattr(skill, "name", ""),
                )
            self._log("==================================")

            return selected

    def route_with_scores(
        self,
        prompt: Any,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        return [
            {
                "name": str(getattr(skill, "name", "")),
                "score": float(getattr(skill, "score", 0.0)),
                "relevance_score": float(
                    getattr(skill, "relevance_score", 0.0)
                ),
                "priority": int(getattr(skill, "priority", 0)),
                "dependencies": list(getattr(skill, "dependencies", []) or []),
            }
            for skill in self.route(prompt, limit)
        ]

    def primary(self, prompt: Any) -> Any:
        skills = self.route(prompt, limit=1)
        return skills[0] if skills else None

    def names(self, prompt: Any, limit: Optional[int] = None) -> List[str]:
        return [
            str(getattr(skill, "name", ""))
            for skill in self.route(prompt, limit)
        ]

    def paths(self, prompt: Any, limit: Optional[int] = None) -> List[Path]:
        return [
            Path(getattr(skill, "path"))
            for skill in self.route(prompt, limit)
            if getattr(skill, "path", None) is not None
        ]

    def diagnostics(
        self,
        prompt: Any,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        self.route(prompt, limit)
        report = dict(self._last_diagnostics)
        report["ready"] = self._ready
        report["module_path"] = (
            str(self._module_path) if self._module_path else None
        )
        report["registry"] = self.registry.statistics()
        return report

    def explain(
        self,
        prompt: Any,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        report = self.diagnostics(prompt, limit)
        self._log("Primary Intent:", report["primary"])
        self._log("Detected Intents:", ", ".join(report["intents"]))
        for item in report["skills"]:
            self._log(f"{item['score']:>8.2f}", item["name"])
        return report

    def exists(self, skill_name: str) -> bool:
        return self.registry.exists(skill_name)

    def get(self, skill_name: str) -> Any:
        return self.registry.get(skill_name)

    def all(self) -> List[Any]:
        return self.registry.all()

    def reload(self, module_path: str | Path | None = None) -> "SkillRouter":
        target = module_path or self._module_path
        if target is None:
            raise RuntimeError("No module path is available for reload.")
        return self.initialize(target)

    def statistics(self) -> Dict[str, Any]:
        return {
            "registry": self.registry.statistics(),
            "skills": len(self.registry),
            "ready": self._ready,
            "module_path": (
                str(self._module_path) if self._module_path else None
            ),
        }

    def export(self, output_file: str | Path) -> None:
        self.registry.export_json(Path(output_file))

    def close(self) -> None:
        with self._lock:
            self.registry.clear()
            self._ready = False
            self._module_path = None
            self._last_diagnostics = {}

    def reset(self) -> "SkillRouter":
        self.close()
        return self

    @property
    def ready(self) -> bool:
        return self._ready

    @property
    def module_path(self) -> Optional[Path]:
        return self._module_path

    @property
    def registry_size(self) -> int:
        return len(self.registry)

    @property
    def skills(self) -> List[Any]:
        return self.registry.all()

    @property
    def categories(self) -> List[str]:
        return self.registry.categories()

    @property
    def actions(self) -> List[str]:
        return self.registry.actions()

    @property
    def tags(self) -> List[str]:
        return self.registry.tags()

    def __len__(self) -> int:
        return len(self.registry)

    def __contains__(self, item: Any) -> bool:
        return self.registry.exists(
            str(getattr(item, "name", item))
        )

    def __iter__(self) -> Iterator[Any]:
        return iter(self.registry)

    def __call__(
        self,
        prompt: Any,
        limit: Optional[int] = None,
    ) -> List[Any]:
        return self.route(prompt, limit)

    def __repr__(self) -> str:
        return (
            "<SkillRouter "
            f"skills={len(self.registry)} "
            f"ready={self._ready}>"
        )
