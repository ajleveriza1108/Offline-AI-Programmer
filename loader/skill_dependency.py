from __future__ import annotations

import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    from .skill_registry import SkillMetadata, SkillRegistry
except ImportError:
    from skill_registry import SkillMetadata, SkillRegistry


class SkillDependency:
    """Resolves relevant recursive dependencies in dependency order.

    Dependency maps in writing modules often contain optional quality helpers.
    Those helpers are included only when they are explicitly required or remain
    strongly relevant compared with the directly routed skills. This prevents a
    simple task from automatically expanding into grammar, quality-review, and
    revision-management chains.
    """


    OPTIONAL_HELPER_TERMS = {
        "analyzer", "analyser", "checker", "editor", "manager",
        "optimizer", "proofreader", "reviewer", "validator",
    }

    def __init__(
        self,
        registry: SkillRegistry,
        minimum_relevance: float = 35.0,
        relative_relevance: float = 0.55,
        max_depth: int = 6,
    ) -> None:
        self.registry = registry
        self.minimum_relevance = float(minimum_relevance)
        self.relative_relevance = min(0.95, max(0.0, float(relative_relevance)))
        self.max_depth = max(1, int(max_depth))
        self._last_skipped: List[Dict[str, str]] = []
        self._last_missing: List[Dict[str, str]] = []
        self._last_cycles: List[List[str]] = []
        self._last_relevance_floor = self.minimum_relevance

    @staticmethod
    def _key(value: Any) -> str:
        return str(value or "").strip().lower()

    @staticmethod
    def _dependencies(skill: Any) -> List[str]:
        value = getattr(skill, "dependencies", []) or []
        if isinstance(value, str):
            return [value]
        return [str(item) for item in value if str(item).strip()]


    @classmethod
    def _is_optional_helper(cls, skill: Any) -> bool:
        name = str(getattr(skill, "name", "") or "").lower()
        tokens = set(name.replace("_", " ").replace("-", " ").split())
        return bool(tokens & cls.OPTIONAL_HELPER_TERMS)

    @staticmethod
    def _required(skill: Any) -> bool:
        value = getattr(skill, "required", None)
        metadata = getattr(skill, "metadata", {}) or {}
        if value is None and isinstance(metadata, dict):
            value = metadata.get("required") or metadata.get("dependency_required")
        if isinstance(value, bool):
            return value
        return str(value or "").strip().lower() in {"1", "true", "yes", "required"}

    @staticmethod
    def _relevance(skill: Any) -> float:
        try:
            return float(getattr(skill, "relevance_score", 0.0))
        except (TypeError, ValueError):
            return 0.0

    def _relevance_floor(self, roots: Sequence[Any], relevant_only: bool) -> float:
        if not relevant_only:
            return 0.0
        values = [self._relevance(skill) for skill in roots if hasattr(skill, "relevance_score")]
        strongest = max(values, default=0.0)
        return max(self.minimum_relevance, strongest * self.relative_relevance)

    def _is_relevant(
        self,
        skill: Any,
        relevant_only: bool,
        relevance_floor: float,
    ) -> bool:
        if not relevant_only or self._required(skill):
            return True

        # Preserve legacy behavior when no ranker information exists.
        if not hasattr(skill, "relevance_score"):
            return True

        return self._relevance(skill) >= relevance_floor

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    def resolve(
        self,
        skills: Sequence[SkillMetadata],
        relevant_only: bool = True,
    ) -> List[SkillMetadata]:
        roots = self.unique(skills)
        root_keys = {self._key(getattr(skill, "name", "")) for skill in roots}
        relevance_floor = self._relevance_floor(roots, relevant_only)
        resolved: List[SkillMetadata] = []
        emitted: Set[str] = set()
        visiting: List[str] = []

        self._last_skipped = []
        self._last_missing = []
        self._last_cycles = []
        self._last_relevance_floor = relevance_floor

        for skill in roots:
            self._resolve(
                skill=skill,
                resolved=resolved,
                emitted=emitted,
                visiting=visiting,
                root_keys=root_keys,
                relevant_only=relevant_only,
                relevance_floor=relevance_floor,
                depth=0,
            )
        return resolved

    def _resolve(
        self,
        skill: SkillMetadata,
        resolved: List[SkillMetadata],
        emitted: Set[str],
        visiting: List[str],
        root_keys: Set[str],
        relevant_only: bool,
        relevance_floor: float,
        depth: int,
    ) -> None:
        name = str(getattr(skill, "name", "")).strip()
        key = self._key(name)
        if not key or key in emitted:
            return
        if key in visiting:
            start = visiting.index(key)
            self._last_cycles.append(visiting[start:] + [key])
            return
        if depth > self.max_depth:
            self._last_skipped.append({"skill": name, "reason": "max_depth"})
            return

        visiting.append(key)
        for dependency_name in self._dependencies(skill):
            dependency = self.registry.get(dependency_name)
            if dependency is None:
                item = {"skill": name, "dependency": dependency_name}
                self._last_missing.append(item)
                self._log("[Missing Dependency]", dependency_name, "required by", name)
                continue

            dependency_key = self._key(getattr(dependency, "name", ""))
            is_direct_root = dependency_key in root_keys

            # Editing, review, analysis, and optimization helpers are optional
            # unless they were directly routed from the user's request or the
            # skill metadata explicitly marks them as required. Domain tags
            # such as "resume" must not pull in Grammar Editor automatically.
            if (
                not is_direct_root
                and self._is_optional_helper(dependency)
                and not self._required(dependency)
            ):
                self._last_skipped.append(
                    {
                        "skill": str(getattr(dependency, "name", dependency_name)),
                        "required_by": name,
                        "reason": "optional_helper_not_directly_requested",
                    }
                )
                continue

            if not is_direct_root and not self._is_relevant(
                dependency,
                relevant_only,
                relevance_floor,
            ):
                self._last_skipped.append(
                    {
                        "skill": str(getattr(dependency, "name", dependency_name)),
                        "required_by": name,
                        "reason": "below_relevance_floor",
                        "relevance": str(self._relevance(dependency)),
                        "floor": str(round(relevance_floor, 4)),
                    }
                )
                continue

            self._resolve(
                skill=dependency,
                resolved=resolved,
                emitted=emitted,
                visiting=visiting,
                root_keys=root_keys,
                relevant_only=relevant_only,
                relevance_floor=relevance_floor,
                depth=depth + 1,
            )

        visiting.pop()
        if key not in emitted:
            emitted.add(key)
            resolved.append(skill)

    def unique(self, skills: Iterable[SkillMetadata]) -> List[SkillMetadata]:
        result: List[SkillMetadata] = []
        seen = set()
        for skill in skills:
            key = self._key(getattr(skill, "name", ""))
            if not key or key in seen:
                continue
            seen.add(key)
            result.append(skill)
        return result

    @staticmethod
    def sort(skills: Sequence[SkillMetadata]) -> List[SkillMetadata]:
        return sorted(
            skills,
            key=lambda skill: (
                -float(getattr(skill, "score", 0.0)),
                -int(getattr(skill, "priority", 0)),
                str(getattr(skill, "name", "")).lower(),
            ),
        )

    def resolve_all(
        self,
        skills: Sequence[SkillMetadata],
        sort: bool = False,
        relevant_only: bool = True,
    ) -> List[SkillMetadata]:
        resolved = self.unique(self.resolve(skills, relevant_only=relevant_only))
        return self.sort(resolved) if sort else resolved

    def dependency_tree(
        self,
        skill: SkillMetadata,
        level: int = 0,
        tree: Optional[List[Tuple[int, str]]] = None,
        relevant_only: bool = False,
        visited: Optional[Set[str]] = None,
    ) -> List[Tuple[int, str]]:
        if tree is None:
            tree = []
        if visited is None:
            visited = set()
        key = self._key(getattr(skill, "name", ""))
        if key in visited:
            return tree
        visited.add(key)
        tree.append((level, str(getattr(skill, "name", ""))))
        floor = self._relevance_floor([skill], relevant_only)
        for dependency_name in self._dependencies(skill):
            dependency = self.registry.get(dependency_name)
            if dependency is None:
                continue
            if relevant_only and not self._is_relevant(dependency, True, floor):
                continue
            self.dependency_tree(
                dependency,
                level + 1,
                tree,
                relevant_only=relevant_only,
                visited=visited,
            )
        return tree

    def flatten(self, skills: Sequence[SkillMetadata]) -> List[SkillMetadata]:
        return self.resolve_all(skills)

    def names(self, skills: Sequence[SkillMetadata]) -> List[str]:
        return [str(getattr(skill, "name", "")) for skill in self.resolve_all(skills)]

    def missing(self, skills: Sequence[SkillMetadata]) -> List[Dict[str, str]]:
        missing: List[Dict[str, str]] = []
        seen_skills: Set[str] = set()

        def inspect(skill: SkillMetadata) -> None:
            key = self._key(getattr(skill, "name", ""))
            if key in seen_skills:
                return
            seen_skills.add(key)
            for dependency_name in self._dependencies(skill):
                dependency = self.registry.get(dependency_name)
                if dependency is None:
                    missing.append(
                        {
                            "skill": str(getattr(skill, "name", "")),
                            "dependency": dependency_name,
                        }
                    )
                else:
                    inspect(dependency)

        for skill in skills:
            inspect(skill)
        return missing

    def validate(self, skills: Sequence[SkillMetadata]) -> Dict[str, object]:
        missing = self.missing(skills)
        return {"valid": not missing, "missing": missing}

    def diagnostics(self, skills: Sequence[SkillMetadata]) -> Dict[str, object]:
        input_skills = list(skills)
        resolved = self.resolve_all(input_skills)
        return {
            "input_count": len(input_skills),
            "resolved_count": len(resolved),
            "relevance_floor": self._last_relevance_floor,
            "missing_dependencies": self.missing(input_skills),
            "skipped_dependencies": list(self._last_skipped),
            "cycles": list(self._last_cycles),
            "skills": [
                {
                    "name": str(getattr(skill, "name", "")),
                    "priority": getattr(skill, "priority", 0),
                    "relevance_score": getattr(skill, "relevance_score", None),
                    "dependencies": self._dependencies(skill),
                }
                for skill in resolved
            ],
        }

    def explain(self, skills: Sequence[SkillMetadata]) -> List[SkillMetadata]:
        resolved = self.resolve_all(skills)
        self._log("\n========== SKILL DEPENDENCIES ==========")
        for skill in resolved:
            dependencies = self._dependencies(skill)
            if dependencies:
                self._log(f"{skill.name} -> {', '.join(dependencies)}")
            else:
                self._log(skill.name)
        for skipped in self._last_skipped:
            self._log("[Skipped]", skipped)
        self._log("========================================\n")
        return resolved

    def __call__(
        self,
        skills: Sequence[SkillMetadata],
        sort: bool = False,
        relevant_only: bool = True,
    ) -> List[SkillMetadata]:
        return self.resolve_all(skills, sort=sort, relevant_only=relevant_only)

    def __len__(self) -> int:
        return len(self.registry)

    def __repr__(self) -> str:
        return (
            f"<SkillDependency skills={len(self.registry)} "
            f"minimum_relevance={self.minimum_relevance} "
            f"relative_relevance={self.relative_relevance}>"
        )
