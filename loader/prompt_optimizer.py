from __future__ import annotations

import re
from typing import List


class PromptOptimizer:
    """Safely reduces prompt noise while preserving Markdown structure."""

    DEFAULT_LIMIT = 12000
    USER_REQUEST_MARKER = "# USER REQUEST"

    def __init__(self, max_characters=None) -> None:
        self.max_characters = max(1, int(max_characters or self.DEFAULT_LIMIT))

    def optimize(self, prompt: str) -> str:
        text = self.remove_blank_lines(str(prompt or ""))
        text = self.remove_duplicate_lines(text)
        return self.trim(text)

    @staticmethod
    def remove_blank_lines(text: str) -> str:
        return re.sub(r"\n[ \t]*\n(?:[ \t]*\n)+", "\n\n", text).strip()

    @staticmethod
    def remove_duplicate_lines(text: str) -> str:
        """Remove only adjacent duplicates; never deduplicate across skills."""
        output: List[str] = []
        previous_key = ""
        for line in text.splitlines():
            stripped = line.strip()
            key = re.sub(r"\s+", " ", stripped.lower())

            if stripped.startswith("#"):
                output.append(line)
                previous_key = ""
                continue

            if key and key == previous_key:
                continue
            output.append(line)
            previous_key = key if key else ""
        return "\n".join(output).strip()

    @staticmethod
    def _trim_boundary(text: str, limit: int) -> str:
        if len(text) <= limit:
            return text
        candidate = text[:limit]
        cut = candidate.rfind("\n")
        if cut < int(limit * 0.60):
            cut = candidate.rfind(" ")
        return candidate[:cut].rstrip() if cut > 0 else candidate.rstrip()

    def trim(self, text: str) -> str:
        if len(text) <= self.max_characters:
            return text

        marker = text.rfind(self.USER_REQUEST_MARKER)
        if marker < 0:
            return self._trim_boundary(text, self.max_characters)

        prefix = text[:marker].rstrip()
        request = text[marker:].lstrip()
        if len(request) >= self.max_characters:
            return request

        separator = "\n\n" if prefix else ""
        prefix_limit = self.max_characters - len(request) - len(separator)
        fitted_prefix = self._trim_boundary(prefix, max(0, prefix_limit))
        return f"{fitted_prefix}{separator if fitted_prefix else ''}{request}".strip()

    @staticmethod
    def estimate_tokens(text: str) -> int:
        return max(1, len(str(text or "")) // 4)

    def statistics(self, original: str, optimized: str) -> dict:
        return {
            "original_characters": len(original),
            "optimized_characters": len(optimized),
            "saved_characters": len(original) - len(optimized),
            "estimated_tokens": self.estimate_tokens(optimized),
        }

    def __call__(self, prompt: str) -> str:
        return self.optimize(prompt)

    def __repr__(self) -> str:
        return f"<PromptOptimizer max={self.max_characters} safe_sections=True>"
