from __future__ import annotations

import re
import sys
from typing import Any, List


class ContextOptimizer:
    """Performs safe final whitespace cleanup without damaging sections.

    PromptBuilder intentionally repeats headings such as ``### PRESERVE`` and
    ``### DO NOT`` inside different active skills. Earlier optimization removed
    repeated headings and bullets globally, leaving orphaned instruction lists.
    This optimizer therefore removes only separator noise, adjacent duplicate
    lines, and excessive blank lines while preserving section boundaries.
    """

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    def optimize(self, prompt: str) -> str:
        text = str(prompt or "")
        original = len(text)
        text = self._remove_rule_noise(text)
        text = self._remove_adjacent_duplicates(text)
        text = self._collapse_blank_lines(text)
        text = text.strip()

        self._log("\n========== CONTEXT OPTIMIZER ==========")
        self._log(f"Original : {original} chars")
        self._log(f"Optimized: {len(text)} chars")
        self._log(f"Saved    : {original - len(text)} chars")
        self._log("=======================================\n")
        return text

    @staticmethod
    def _remove_rule_noise(text: str) -> str:
        output: List[str] = []
        previous_rule = False
        for line in text.splitlines():
            is_rule = line.strip() in {"---", "\\---"}
            if is_rule and previous_rule:
                continue
            previous_rule = is_rule
            output.append(line)
        return "\n".join(output)

    @staticmethod
    def _remove_adjacent_duplicates(text: str) -> str:
        output: List[str] = []
        previous_key = ""
        for line in text.splitlines():
            stripped = line.strip()
            key = re.sub(r"\s+", " ", stripped.lower())

            # Never deduplicate headings globally or locally. A repeated heading
            # can legitimately begin the same section in another active skill.
            if stripped.startswith("#"):
                output.append(line)
                previous_key = ""
                continue

            if key and key == previous_key:
                continue
            output.append(line)
            previous_key = key if key else ""
        return "\n".join(output)

    @staticmethod
    def _collapse_blank_lines(text: str) -> str:
        return re.sub(r"\n[ \t]*\n(?:[ \t]*\n)+", "\n\n", text)

    # Backward-compatible method names used by older callers.
    def _remove_duplicate_rules(self, text: str) -> str:
        return self._remove_rule_noise(text)

    @staticmethod
    def _remove_duplicate_headings(text: str) -> str:
        return text

    @staticmethod
    def _remove_duplicate_bullets(text: str) -> str:
        return text

    def diagnostics(self, prompt: str) -> dict:
        text = str(prompt or "")
        return {
            "characters": len(text),
            "lines": len(text.splitlines()),
            "words": len(text.split()),
        }

    def __call__(self, prompt: str) -> str:
        return self.optimize(prompt)

    def __repr__(self) -> str:
        return "<ContextOptimizer safe_sections=True>"
