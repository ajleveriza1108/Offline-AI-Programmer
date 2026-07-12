from __future__ import annotations

import math
import re
from typing import Any, Iterable, List, Sequence, Set, Tuple


class SkillRanker:
    """Ranks dynamically discovered skills for developer requests.

    No skill filenames are hard-coded. Ranking uses the metadata loaded by the
    registry: names, aliases, actions, tags, categories, descriptions, priority,
    and classifier intents.
    """

    GENERIC_TERMS = {
        "a", "an", "and", "assistant", "build", "builder", "create", "creator",
        "developer", "development", "engine", "for", "generate", "generator",
        "help", "in", "manager", "of", "on", "or", "project", "prompt",
        "quality", "review", "skill", "specialist", "the", "to", "tool",
        "write", "writer",
    }

    STEM_REPLACEMENTS = {
        "requirements": "requirement",
        "analysis": "analyze",
        "analyzer": "analyze",
        "architecture": "architect",
        "documentation": "document",
        "debugging": "debug",
        "debugger": "debug",
        "explanation": "explain",
        "refactoring": "refactor",
        "reviewer": "review",
        "testing": "test",
        "tester": "test",
        "generation": "generate",
        "generator": "generate",
        "optimization": "optimize",
        "optimizer": "optimize",
        "deployment": "deploy",
        "accessibility": "accessible",
        "responsive": "respond",
        "javascript": "javascript",
        "powershell": "powershell",
        "frontend": "frontend",
        "backend": "backend",
        "database": "database",
        "structured": "structure",
        "evaluation": "evaluate",
        "evaluator": "evaluate",
        "injection": "inject",
        "retrieval": "retrieve",
        "workflow": "workflow",
    }

    def __init__(
        self,
        minimum_score: float = 52.0,
        relative_floor: float = 0.55,
        max_selected: int = 4,
    ) -> None:
        self.minimum_score = float(minimum_score)
        self.relative_floor = min(0.95, max(0.05, float(relative_floor)))
        self.max_selected = max(1, int(max_selected))

    @staticmethod
    def _normalize(text: Any) -> str:
        value = str(text or "").lower().replace("_", " ").replace("-", " ")
        return re.sub(r"\s+", " ", value).strip()

    @classmethod
    def _stem(cls, token: str) -> str:
        token = token.lower().strip()
        if token in cls.STEM_REPLACEMENTS:
            return cls.STEM_REPLACEMENTS[token]

        for suffix in (
            "izations", "ization", "ations", "ation", "ments", "ment",
            "ingly", "edly", "nesses", "ness",
        ):
            if len(token) > len(suffix) + 3 and token.endswith(suffix):
                token = token[: -len(suffix)]
                break

        for suffix in ("ists", "ers", "ors", "ing", "ed", "ies", "es", "s"):
            if len(token) > len(suffix) + 3 and token.endswith(suffix):
                if suffix == "ies":
                    token = token[:-3] + "y"
                else:
                    token = token[: -len(suffix)]
                break
        return token

    @classmethod
    def _tokens(cls, text: Any) -> List[str]:
        return [
            cls._stem(word)
            for word in re.findall(r"[a-z0-9+#.]+", cls._normalize(text))
        ]

    @classmethod
    def _token_set(cls, values: Iterable[Any]) -> Set[str]:
        result: Set[str] = set()
        for value in values:
            result.update(cls._tokens(value))
        return result

    @staticmethod
    def _values(skill: Any, attribute: str) -> List[str]:
        value = getattr(skill, attribute, []) or []
        if isinstance(value, str):
            return [value]
        return [str(item) for item in value if str(item).strip()]

    @classmethod
    def _meaningful(cls, values: Iterable[Any]) -> Set[str]:
        return {
            token for token in cls._token_set(values)
            if token and token not in cls.GENERIC_TERMS and len(token) > 1
        }

    @staticmethod
    def _priority_bonus(skill: Any) -> float:
        try:
            priority = int(getattr(skill, "priority", 50))
        except (TypeError, ValueError):
            priority = 50
        return max(0.0, min(20.0, priority / 5.0))

    @staticmethod
    def _exact_phrase_score(prompt: str, phrases: Iterable[str], weight: float) -> float:
        score = 0.0
        normalized_prompt = f" {prompt} "
        for phrase in phrases:
            normalized = re.sub(r"\s+", " ", str(phrase or "").lower().replace("_", " ").replace("-", " ")).strip()
            if len(normalized) < 3:
                continue
            if f" {normalized} " in normalized_prompt:
                score += weight
            elif normalized in prompt and len(normalized.split()) >= 2:
                score += weight * 0.75
        return score

    def _score(
        self,
        skill: Any,
        prompt: str,
        intents: Sequence[str],
    ) -> Tuple[float, float]:
        normalized_prompt = self._normalize(prompt)
        prompt_tokens = self._meaningful([normalized_prompt])
        intent_tokens = self._meaningful(intents)
        primary_intent_tokens = self._meaningful(intents[:1])

        name = str(getattr(skill, "name", "") or "")
        aliases = self._values(skill, "aliases")
        actions = self._values(skill, "actions")
        tags = self._values(skill, "tags")
        categories = self._values(skill, "category")
        description = str(getattr(skill, "description", "") or "")

        name_tokens = self._meaningful([name])
        alias_tokens = self._meaningful(aliases)
        action_tokens = self._meaningful(actions)
        tag_tokens = self._meaningful(tags)
        category_tokens = self._meaningful(categories)
        description_tokens = self._meaningful([description])

        name_overlap = prompt_tokens & name_tokens
        alias_overlap = prompt_tokens & alias_tokens
        action_overlap = prompt_tokens & action_tokens
        tag_overlap = prompt_tokens & tag_tokens
        category_overlap = prompt_tokens & category_tokens
        description_overlap = prompt_tokens & description_tokens

        intent_name = intent_tokens & name_tokens
        intent_alias = intent_tokens & alias_tokens
        intent_action = intent_tokens & action_tokens
        intent_tag = intent_tokens & tag_tokens
        intent_category = intent_tokens & category_tokens
        intent_description = intent_tokens & description_tokens
        primary_name = primary_intent_tokens & name_tokens
        primary_alias = primary_intent_tokens & alias_tokens
        primary_action = primary_intent_tokens & action_tokens
        primary_tag = primary_intent_tokens & tag_tokens

        relevance = 0.0
        relevance += self._exact_phrase_score(normalized_prompt, [name], 150.0)
        relevance += self._exact_phrase_score(normalized_prompt, aliases, 115.0)
        relevance += self._exact_phrase_score(normalized_prompt, actions, 90.0)
        relevance += self._exact_phrase_score(normalized_prompt, tags, 60.0)

        relevance += 92.0 * len(name_overlap)
        relevance += 67.0 * len(alias_overlap)
        relevance += 52.0 * len(action_overlap)
        relevance += 42.0 * len(tag_overlap)
        relevance += 25.0 * len(category_overlap)

        relevance += 170.0 * len(intent_name)
        relevance += 135.0 * len(intent_alias)
        relevance += 110.0 * len(intent_action)
        relevance += 88.0 * len(intent_tag)
        relevance += 65.0 * len(intent_category)
        relevance += 38.0 * len(intent_description)

        # The classifier's first intent is the strongest task signal.
        relevance += 190.0 * len(primary_name)
        relevance += 155.0 * len(primary_alias)
        relevance += 130.0 * len(primary_action)
        relevance += 105.0 * len(primary_tag)

        if len(description_overlap) >= 2:
            relevance += min(36.0, 9.0 * len(description_overlap))

        strong_signal = any(
            (
                name_overlap,
                alias_overlap,
                action_overlap,
                intent_name,
                intent_alias,
                intent_action,
                intent_tag,
                intent_category,
            )
        ) or self._exact_phrase_score(normalized_prompt, [name, *aliases, *actions], 1.0) > 0

        if not strong_signal:
            relevance = 0.0

        intent_set = {str(value).strip().lower() for value in intents}
        category_text = " ".join(self._normalize(value) for value in categories)
        name_text = self._normalize(name)

        # Specialized debugging and prompt skills require their own domain
        # signal. A generic word such as "debug" must not activate every
        # debugger in the registry.
        prompt_intents = {
            "prompt_creation", "prompt_refinement", "system_prompt",
            "task_decomposition", "persona_design", "context_building",
            "few_shot", "structured_output", "prompt_evaluation",
            "prompt_testing", "prompt_optimization", "model_adaptation",
            "prompt_debugging", "prompt_injection", "rag", "agent_workflow",
        }
        web_intents = {
            "html", "css", "react", "frontend", "backend", "full_stack",
            "api", "database", "browser_debugging", "responsive_design",
            "accessibility", "web_security", "deployment",
        }

        if "prompt engineering" in category_text and not (
            intent_set & prompt_intents
        ):
            relevance = 0.0

        browser_failure_terms = {
            "error", "fail", "debug", "broken", "issue", "problem",
            "console", "cors", "exception", "crash",
        }
        browser_context_terms = {
            "browser", "devtools", "network", "render", "dom", "cookie",
            "cache", "frontend", "page",
        }
        if "browser debugger" in name_text and not (
            "browser_debugging" in intent_set
            or (
                prompt_tokens & browser_context_terms
                and prompt_tokens & browser_failure_terms
            )
            or (
                intent_set & web_intents
                and prompt_tokens & browser_failure_terms
            )
        ):
            relevance = 0.0

        if "error log analyzer" in name_text and not (
            intent_set & {"error_analysis", "debugging"}
            or prompt_tokens & {
                "error", "traceback", "exception", "log", "stack",
                "compiler", "terminal", "crash",
            }
        ):
            relevance = 0.0

        if name_text == "debugger" and "prompt_debugging" in intent_set:
            relevance *= 0.20

        # A domain-only match may support a skill but should not dominate.
        if relevance and category_overlap and not (
            name_overlap or alias_overlap or action_overlap
            or intent_name or intent_alias or intent_action or intent_tag
        ):
            relevance *= 0.45

        score = relevance + self._priority_bonus(skill) if relevance > 0 else 0.0
        return round(score, 4), round(relevance, 4)

    @staticmethod
    def _enabled_skills(registry: Any) -> List[Any]:
        if hasattr(registry, "enabled"):
            try:
                return list(registry.enabled())
            except TypeError:
                pass
        return [
            skill for skill in list(registry)
            if bool(getattr(skill, "enabled", True))
        ]

    def rank(self, registry: Any, prompt: str, intents=None) -> List[Any]:
        normalized_intents = [str(item).lower() for item in (intents or [])]
        ranked = self._enabled_skills(registry)
        for skill in ranked:
            score, relevance = self._score(skill, prompt, normalized_intents)
            skill.score = score
            setattr(skill, "relevance_score", relevance)
        return self.sort(ranked)

    def _fallback(self, registry: Any, prompt: str, ranked: Sequence[Any]) -> List[Any]:
        lowered = self._normalize(prompt)
        development_terms = {
            "code", "program", "software", "script", "project", "application",
            "website", "repository", "developer", "function", "class", "module",
        }
        if development_terms & set(self._tokens(lowered)):
            getter = getattr(registry, "get", None)
            if callable(getter):
                for name in ("Requirement Analyst", "Code Generator"):
                    skill = getter(name)
                    if skill is not None and bool(getattr(skill, "enabled", True)):
                        setattr(skill, "relevance_score", 1.0)
                        skill.score = self._priority_bonus(skill)
                        return [skill]

        non_engine = [
            skill for skill in ranked
            if "engine" not in self._meaningful(self._values(skill, "category"))
        ]
        return list(non_engine or ranked)[:1]

    def top(
        self,
        registry: Any,
        prompt: str,
        intents=None,
        limit: int = 10,
    ) -> List[Any]:
        requested = max(0, int(limit))
        if requested == 0:
            return []

        effective = min(requested, self.max_selected)
        ranked = self.rank(registry, prompt, intents)
        relevant = [
            skill for skill in ranked
            if float(getattr(skill, "relevance_score", 0.0)) >= self.minimum_score
        ]

        if relevant:
            strongest = float(getattr(relevant[0], "score", 0.0))
            floor = max(self.minimum_score, strongest * self.relative_floor)
            selected = [
                skill for skill in relevant
                if float(getattr(skill, "score", 0.0)) >= floor
            ]
            return selected[:effective]

        return self._fallback(registry, prompt, ranked)[:effective]

    def by_category(self, skills, category) -> List[Any]:
        key = self._normalize(category)
        return [
            skill for skill in skills
            if key in map(self._normalize, self._values(skill, "category"))
        ]

    def by_action(self, skills, action) -> List[Any]:
        key = self._normalize(action)
        return [
            skill for skill in skills
            if key in map(self._normalize, self._values(skill, "actions"))
        ]

    def by_tag(self, skills, tag) -> List[Any]:
        key = self._normalize(tag)
        return [
            skill for skill in skills
            if key in map(self._normalize, self._values(skill, "tags"))
        ]

    @staticmethod
    def sort(skills) -> List[Any]:
        return sorted(
            skills,
            key=lambda skill: (
                -float(getattr(skill, "score", 0.0)),
                -int(getattr(skill, "priority", 0)),
                str(getattr(skill, "name", "")).lower(),
            ),
        )

    def rerank(self, skills, prompt, intents=None) -> List[Any]:
        normalized_intents = [str(item).lower() for item in (intents or [])]
        result = list(skills)
        for skill in result:
            score, relevance = self._score(skill, prompt, normalized_intents)
            skill.score = score
            setattr(skill, "relevance_score", relevance)
        return self.sort(result)

    def __call__(self, registry, prompt, intents=None, limit=10) -> List[Any]:
        return self.top(registry, prompt, intents, limit)

    def __repr__(self) -> str:
        return (
            "<SkillRanker "
            f"minimum_score={self.minimum_score} "
            f"relative_floor={self.relative_floor} "
            f"max_selected={self.max_selected}>"
        )
