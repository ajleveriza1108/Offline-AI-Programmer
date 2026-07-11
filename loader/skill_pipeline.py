from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

from manifest_loader import ManifestLoader
from module_loader import ModuleLoader
from runtime import Runtime


class SkillPipeline:
    """Discovers enabled modules and builds prompts for the selected module."""

    def __init__(self) -> None:
        self.root = Path(__file__).resolve().parents[1]
        self.runtime = Runtime()
        self.modules: Dict[str, Dict[str, Any]] = {}
        self.module_loader = ModuleLoader()
        self.manifest_loader = ManifestLoader()
        self._last_module = ""
        self._last_error = ""
        self.load_modules()

    def load_modules(self) -> None:
        skills_root = self.root / "Skills"
        discovered = self.module_loader.discover(skills_root)

        for module in discovered.values():
            manifest = self.manifest_loader.load(module["path"])
            if manifest is None or not manifest.get("enabled", True):
                continue
            self.modules[manifest["id"]] = {
                "manifest": manifest,
                "path": module["path"],
            }

    def available_modules(self):
        return list(self.modules.keys())

    def module(self, module_id):
        return self.modules.get(module_id)

    def process(self, prompt, module="writing_assistant", context=""):
        current = self.module(module)
        self._last_module = str(module or "")
        self._last_error = ""

        if current is None:
            self._last_error = f"Module '{module}' not found."
            print(f"[SkillPipeline] ERROR: {self._last_error}", file=sys.stderr, flush=True)
            print(
                f"[SkillPipeline] Available modules: {self.available_modules()}",
                file=sys.stderr,
                flush=True,
            )
            return str(prompt or "")

        return self.runtime.create_prompt(current["path"], prompt, context)

    def diagnostics(self):
        builder = self.runtime._builder_report() if self.runtime.builder else {}
        input_report = dict(getattr(self.runtime, "_last_input_diagnostics", {}) or {})
        return {
            "modules": len(self.modules),
            "names": self.available_modules(),
            "selected_module": self._last_module,
            "error": self._last_error,
            "runtime": self.runtime.statistics() if self.runtime.ready else {"ready": False},
            "input": input_report,
            "builder": builder,
            "selected_skills": list(builder.get("included_skills", [])),
            "selection_reasons": list(builder.get("selection_reasons", [])),
            "rejected_candidates": list(builder.get("rejected_candidates", [])),
            "task_output_contract": builder.get("task_output_contract", ""),
            "translation_target": builder.get("translation_target", ""),
            "requested_email_count": builder.get("requested_email_count"),
        }

    def reload(self):
        self.modules.clear()
        self.load_modules()
