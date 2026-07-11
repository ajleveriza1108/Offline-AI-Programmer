from __future__ import annotations

import re
from typing import Any, Iterable, List, Sequence, Set


class SkillConflictResolver:
    """Deduplicates skills and honors explicit conflicts when declared.

    Sharing a category is not a conflict. Multiple writing skills often need to
    cooperate, and category-based collapsing previously removed valid skills and
    failed when categories were stored as lists.
    """

    @staticmethod
    def _key(value: Any) -> str:
        text = str(value or "").strip().lower().replace("_", " ").replace("-", " ")
        return re.sub(r"\s+", " ", text)

    @classmethod
    def _name(cls, skill: Any) -> str:
        return cls._key(getattr(skill, "name", ""))

    @classmethod
    def _values(cls, value: Any) -> Set[str]:
        if value is None:
            return set()
        if isinstance(value, str):
            values: Iterable[Any] = re.split(r"[,;|]", value)
        elif isinstance(value, (list, tuple, set)):
            values = value
        else:
            values = [value]
        return {cls._key(item) for item in values if cls._key(item)}

    @classmethod
    def _conflicts(cls, skill: Any) -> Set[str]:
        metadata = getattr(skill, "metadata", {}) or {}
        values = getattr(skill, "conflicts", None)
        if values is None and isinstance(metadata, dict):
            values = metadata.get("conflicts")
        return cls._values(values)

    @staticmethod
    def _rank(skill: Any) -> tuple[float, float, str]:
        try:
            score = float(getattr(skill, "score", 0.0))
        except (TypeError, ValueError):
            score = 0.0
        try:
            priority = float(getattr(skill, "priority", 0.0))
        except (TypeError, ValueError):
            priority = 0.0
        return score, priority, str(getattr(skill, "name", "")).lower()

    def resolve(self, skills: Sequence[Any]) -> List[Any]:
        unique: List[Any] = []
        seen = set()

        # Preserve the caller's relevance/execution order while removing exact
        # duplicates. Do not group by category.
        for skill in skills:
            key = self._name(skill)
            if not key or key in seen:
                continue
            seen.add(key)
            unique.append(skill)

        if not unique:
            return []

        result: List[Any] = []
        for candidate in unique:
            candidate_name = self._name(candidate)
            candidate_conflicts = self._conflicts(candidate)
            replaced = False

            for index, current in enumerate(result):
                current_name = self._name(current)
                current_conflicts = self._conflicts(current)
                if (
                    current_name not in candidate_conflicts
                    and candidate_name not in current_conflicts
                ):
                    continue

                if self._rank(candidate) > self._rank(current):
                    result[index] = candidate
                replaced = True
                break

            if not replaced:
                result.append(candidate)

        return result

    def names(self, skills: Sequence[Any]) -> List[str]:
        return [str(getattr(skill, "name", "")) for skill in self.resolve(skills)]

    def __call__(self, skills: Sequence[Any]) -> List[Any]:
        return self.resolve(skills)

    def __repr__(self) -> str:
        return "<SkillConflictResolver explicit_only=True>"
