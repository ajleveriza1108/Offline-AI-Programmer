from __future__ import annotations

import math
import re
from typing import Any, Dict, Iterable, List, Sequence, Set, Tuple


class SkillRanker:
    """Ranks filesystem-discovered skills by contextual relevance.

    Selection is capability-aware rather than score-only. This prevents a broad
    parent match such as ``email`` from activating a specialized skill such as
    an email-campaign writer unless the campaign concept is also requested. It
    also preserves secondary explicit actions such as proofreading, grammar
    correction, tone conversion, SEO, and workflow design even when their raw
    scores are lower than the primary writing skill.
    """

    GENERIC_TERMS = {
        "a", "an", "and", "article", "assistant", "builder", "content",
        "create", "creator", "draft", "engine", "final", "for", "generate",
        "generator", "in", "manager", "message", "of", "on", "or", "post",
        "professional", "prompt", "quality", "report", "review", "skill",
        "summary", "the", "to", "tool", "write", "writer", "writing",
        "writ", "build", "manag", "generat", "creat", "document",
    }

    ROLE_TERMS = {
        "assistant", "analyz", "assess", "builder", "checker", "creator",
        "editor", "engine", "evaluat", "generator", "inspector", "manager",
        "orchestrator", "reviewer", "specialist", "tool", "writer",
        "writ", "build", "creat", "generat", "edit", "review", "check",
    }

    ANALYSIS_ROLE_TERMS = {
        "analyz", "assess", "detect", "diagnos", "evaluat", "inspect",
        "review", "check", "score", "audit",
    }

    ACTION_ROLE_TERMS = {
        "build", "chang", "compose", "correct", "creat", "design", "draft",
        "edit", "format", "generat", "optim", "proofread", "rewrit",
        "simpl", "summar", "translat", "writ",
    }

    INTENT_TERMS: Dict[str, Set[str]] = {
        "api": {"api", "endpoint", "http", "request", "response", "rest", "graphql", "sdk"},
        "resume": {"resume", "cv", "career", "ats", "profile"},
        "cover_letter": {"cover", "letter", "application"},
        "email": {"email", "mail"},
        "sop": {"sop", "procedure", "operat", "instruction"},
        "workflow": {"workflow", "process", "flow", "handoff", "approval", "pipeline"},
        "documentation": {"document", "manual", "guide", "readme", "technical"},
        "blog": {"blog", "article"},
        "story": {"story", "fiction", "novel", "narrative"},
        "report": {"report"},
        "proposal": {"proposal"},
        "business_plan": {"business", "plan"},
        "marketing": {"marketing", "advertis", "campaign", "sales", "product"},
        "research": {"research", "academic", "citation", "thesis", "dissertation"},
        "seo": {"seo", "keyword", "search", "optim"},
        "prompt_engineering": {"prompt", "instruction", "system", "few", "zero"},
        "training": {"training", "onboard", "lesson"},
        "sermon": {"sermon", "homily", "biblical", "preach"},
        "translate": {"translat", "language", "localiz"},
        "proofread": {"proofread", "grammar", "spell", "punctuat", "correct", "edit"},
        "rewrite": {"rewrit", "rephras", "paraphras", "edit", "chang"},
        "summarize": {"summar", "brief", "condens", "overview"},
        "expand": {"expand", "elaborat", "lengthen"},
        "shorten": {"shorten", "condens", "concise"},
        "simplify": {"simpl", "plain", "beginner"},
        "tone": {"tone", "style", "warm", "empathetic", "friendly", "formal", "casual", "persuasive", "chang"},
    }

    TRANSFORM_CUES = {
        "build", "chang", "compose", "correct", "creat", "design", "draft",
        "edit", "fix", "generat", "make", "proofread", "rephras", "rewrit",
        "simpl", "summar", "translat", "writ",
    }

    ANALYSIS_CUES = {
        "analyz", "assess", "audit", "detect", "diagnos", "evaluat",
        "inspect", "review", "score",
    }

    def __init__(
        self,
        minimum_score: float = 55.0,
        relative_floor: float = 0.48,
        max_selected: int = 3,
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
        replacements = (
            ("documentation", "document"),
            ("documenting", "document"),
            ("proofreading", "proofread"),
            ("proofreader", "proofread"),
            ("translation", "translat"),
            ("translator", "translat"),
            ("translate", "translat"),
            ("summarization", "summar"),
            ("summarizer", "summar"),
            ("summarize", "summar"),
            ("simplification", "simpl"),
            ("simplifier", "simpl"),
            ("simplify", "simpl"),
            ("rewriting", "rewrit"),
            ("rewriter", "rewrit"),
            ("rewrite", "rewrit"),
            ("optimization", "optim"),
            ("optimizer", "optim"),
            ("optimize", "optim"),
            ("analyzer", "analyz"),
            ("analyser", "analyz"),
            ("analyze", "analyz"),
            ("analysis", "analyz"),
            ("evaluator", "evaluat"),
            ("evaluate", "evaluat"),
            ("evaluation", "evaluat"),
            ("reviewer", "review"),
            ("editor", "edit"),
            ("editing", "edit"),
            ("changer", "chang"),
            ("changing", "chang"),
            ("writer", "writ"),
            ("writing", "writ"),
            ("builder", "build"),
            ("creator", "creat"),
            ("generator", "generat"),
            ("manager", "manag"),
        )
        for source, target in replacements:
            if token == source:
                return target
        for suffix in ("ization", "ation", "ments", "ment", "ingly", "edly"):
            if len(token) > len(suffix) + 3 and token.endswith(suffix):
                token = token[: -len(suffix)]
                break
        for suffix in ("ists", "ers", "ors", "ing", "ed", "es", "s"):
            if len(token) > len(suffix) + 3 and token.endswith(suffix):
                token = token[: -len(suffix)]
                break
        return token

    @classmethod
    def _tokens(cls, text: Any) -> List[str]:
        return [
            cls._stem(word)
            for word in re.findall(r"[a-z0-9]+", cls._normalize(text))
        ]

    @classmethod
    def _token_set(cls, values: Iterable[Any]) -> Set[str]:
        tokens: Set[str] = set()
        for value in values:
            tokens.update(cls._tokens(value))
        return tokens

    @classmethod
    def _specific_tokens(cls, value: Any) -> Set[str]:
        return {
            token
            for token in cls._tokens(value)
            if token
            and token not in cls.GENERIC_TERMS
            and token not in cls.ROLE_TERMS
            and len(token) > 1
        }

    @classmethod
    def _prompt_tokens(cls, value: Any) -> Set[str]:
        excluded = cls.GENERIC_TERMS - cls.TRANSFORM_CUES - cls.ANALYSIS_CUES
        return {
            token
            for token in cls._tokens(value)
            if token and token not in excluded and len(token) > 1
        }

    @staticmethod
    def _values(skill: Any, attribute: str) -> List[str]:
        value = getattr(skill, attribute, [])
        if isinstance(value, str):
            return [value]
        return [str(item) for item in (value or [])]

    @staticmethod
    def _enabled_skills(registry: Any) -> List[Any]:
        if hasattr(registry, "enabled"):
            return list(registry.enabled())
        return [skill for skill in registry if getattr(skill, "enabled", True)]

    def _priority_bonus(self, skill: Any) -> float:
        try:
            priority = float(getattr(skill, "priority", 0))
        except (TypeError, ValueError):
            priority = 0.0
        sign = -1.0 if priority < 0 else 1.0
        return sign * min(18.0, math.log1p(abs(priority)) * 2.5)

    def _phrase_score(self, prompt: str, phrase: str, weight: float) -> float:
        phrase = self._normalize(phrase)
        if not phrase:
            return 0.0
        pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
        return weight if re.search(pattern, prompt) else 0.0

    @classmethod
    def _field_tokens(cls, skill: Any) -> Dict[str, Set[str]]:
        return {
            "name": cls._specific_tokens(getattr(skill, "name", "")),
            "aliases": cls._token_set(cls._values(skill, "aliases")) - cls.GENERIC_TERMS - cls.ROLE_TERMS,
            "actions": cls._token_set(cls._values(skill, "actions")) - cls.GENERIC_TERMS - cls.ROLE_TERMS,
            "tags": cls._token_set(cls._values(skill, "tags")) - cls.GENERIC_TERMS - cls.ROLE_TERMS,
            "categories": cls._token_set(cls._values(skill, "category")) - cls.GENERIC_TERMS - cls.ROLE_TERMS,
            "description": cls._specific_tokens(getattr(skill, "description", "")),
            "role": cls._token_set([getattr(skill, "name", "")]) & (cls.ANALYSIS_ROLE_TERMS | cls.ACTION_ROLE_TERMS),
        }

    @classmethod
    def _intent_terms(cls, intent: str) -> Set[str]:
        key = str(intent or "").strip().lower()
        return set(cls.INTENT_TERMS.get(key, cls._specific_tokens(key)))

    @classmethod
    def _is_transform_request(cls, prompt_tokens: Set[str]) -> bool:
        return bool(prompt_tokens & cls.TRANSFORM_CUES)

    @classmethod
    def _is_analysis_request(cls, prompt_tokens: Set[str]) -> bool:
        return bool(prompt_tokens & cls.ANALYSIS_CUES)

    @classmethod
    def _negates_transform(cls, prompt: str) -> bool:
        text = cls._normalize(prompt)
        patterns = (
            r"\bwithout (?:rewrit|rephras|chang|edit)(?:ing)?\b",
            r"\bdo not (?:rewrit|rephras|chang|edit)\b",
            r"\bdon t (?:rewrit|rephras|chang|edit)\b",
            r"\bno (?:rewrit|rephras|chang|edit)(?:ing)?\b",
            r"\bonly analyz\b",
            r"\banalyz(?:e|ing)? only\b",
        )
        return any(re.search(pattern, text) for pattern in patterns)

    def _role_adjustment(
        self,
        fields: Dict[str, Set[str]],
        prompt_tokens: Set[str],
        prompt: str = "",
    ) -> float:
        role = fields["role"]
        transform = self._is_transform_request(prompt_tokens)
        analysis = self._is_analysis_request(prompt_tokens)
        negated_transform = self._negates_transform(prompt)

        if negated_transform and analysis:
            if role & self.ANALYSIS_ROLE_TERMS:
                return 1.90
            if role & self.ACTION_ROLE_TERMS:
                return 0.08

        if transform and not analysis and role & self.ANALYSIS_ROLE_TERMS:
            return 0.30
        if transform and role & self.ACTION_ROLE_TERMS:
            return 1.08
        if analysis and not transform and role & self.ANALYSIS_ROLE_TERMS:
            return 1.55
        if analysis and not transform and role & self.ACTION_ROLE_TERMS:
            return 0.30
        return 1.0

    def _score(
        self,
        skill: Any,
        prompt: str,
        intents: Sequence[str],
    ) -> Tuple[float, float]:
        prompt_normalized = self._normalize(prompt)
        prompt_tokens = self._prompt_tokens(prompt_normalized)
        intent_tokens = self._token_set(intents)
        intent_tokens.difference_update(self.GENERIC_TERMS)

        name = str(getattr(skill, "name", ""))
        aliases = self._values(skill, "aliases")
        fields = self._field_tokens(skill)

        exact = self._phrase_score(prompt_normalized, name, 320.0)
        for alias in aliases:
            exact = max(exact, self._phrase_score(prompt_normalized, alias, 270.0))

        name_overlap = prompt_tokens & fields["name"]
        alias_overlap = prompt_tokens & fields["aliases"]
        action_overlap = prompt_tokens & fields["actions"]
        tag_overlap = prompt_tokens & fields["tags"]
        category_overlap = prompt_tokens & fields["categories"]
        description_overlap = prompt_tokens & fields["description"]

        intent_name = intent_tokens & fields["name"]
        intent_action = intent_tokens & fields["actions"]
        intent_tag = intent_tokens & fields["tags"]
        intent_category = intent_tokens & fields["categories"]
        intent_description = intent_tokens & fields["description"]

        name_coverage = (
            len(name_overlap) / len(fields["name"])
            if fields["name"]
            else 0.0
        )
        intent_name_coverage = (
            len(intent_name) / len(fields["name"])
            if fields["name"]
            else 0.0
        )

        relevance = exact
        relevance += 105.0 * len(name_overlap) * (0.40 + 0.60 * name_coverage)
        relevance += 70.0 * len(alias_overlap)
        relevance += 55.0 * len(action_overlap)
        relevance += 45.0 * len(tag_overlap)
        relevance += 24.0 * len(category_overlap)

        relevance += 165.0 * len(intent_name) * (0.45 + 0.55 * intent_name_coverage)
        relevance += 115.0 * len(intent_action)
        relevance += 95.0 * len(intent_tag)
        relevance += 70.0 * len(intent_category)
        relevance += 45.0 * len(intent_description)

        if len(description_overlap) >= 2:
            relevance += min(36.0, 9.0 * len(description_overlap))

        strong_signals = (
            bool(exact)
            or bool(name_overlap)
            or bool(alias_overlap)
            or bool(intent_name)
            or bool(intent_action)
            or bool(intent_tag)
            or bool(intent_category)
        )

        # A multi-concept skill must match its distinguishing concepts. This is
        # what keeps "email" from automatically selecting "email campaign".
        if (
            relevance > 0
            and not exact
            and len(fields["name"]) > 1
            and max(name_coverage, intent_name_coverage) < 1.0
        ):
            coverage = max(name_coverage, intent_name_coverage, 0.15)
            relevance *= max(0.22, coverage ** 1.65)

        relevance *= self._role_adjustment(fields, prompt_tokens, prompt_normalized)

        is_engine = "engine" in self._token_set(self._values(skill, "category"))
        if is_engine and not (exact or intent_name or intent_action or name_overlap):
            relevance *= 0.18

        if not strong_signals:
            relevance = 0.0

        score = relevance + self._priority_bonus(skill) if relevance > 0 else 0.0
        return round(score, 4), round(relevance, 4)

    def _intent_affinity(
        self,
        skill: Any,
        intent: str,
        prompt: str,
    ) -> float:
        terms = self._intent_terms(intent)
        if not terms:
            return 0.0

        fields = self._field_tokens(skill)
        prompt_tokens = self._prompt_tokens(prompt)
        prompt_cues = prompt_tokens & terms

        affinity = 0.0
        affinity += 70.0 * len(fields["name"] & prompt_cues)
        affinity += 52.0 * len(fields["aliases"] & prompt_cues)
        affinity += 44.0 * len((fields["actions"] | fields["tags"]) & prompt_cues)
        affinity += 12.0 * len(fields["description"] & prompt_cues)

        affinity += 42.0 * len(fields["name"] & terms)
        affinity += 30.0 * len(fields["aliases"] & terms)
        affinity += 28.0 * len((fields["actions"] | fields["tags"]) & terms)
        affinity += 8.0 * len(fields["description"] & terms)

        normalized_name = self._normalize(getattr(skill, "name", ""))
        normalized_intent = self._normalize(intent).replace("_", " ")
        if normalized_intent and normalized_intent in normalized_name:
            affinity += 95.0

        # Prefer a specialized skill when every distinguishing word in its
        # filesystem name is present, even when those words are separated in
        # the user's sentence (for example, "three-email welcome campaign").
        if fields["name"] and fields["name"].issubset(prompt_tokens):
            affinity += 150.0 if len(fields["name"]) > 1 else 25.0

        affinity *= self._role_adjustment(fields, prompt_tokens, prompt)
        return round(affinity, 4)

    def _covered_intents(
        self,
        skill: Any,
        intents: Sequence[str],
        prompt: str,
    ) -> Set[str]:
        return {
            intent
            for intent in intents
            if intent != "write" and self._intent_affinity(skill, intent, prompt) >= 35.0
        }

    def rank(self, registry: Any, prompt: str, intents=None) -> List[Any]:
        normalized_intents = [str(item).lower() for item in (intents or [])]
        ranked = self._enabled_skills(registry)
        for skill in ranked:
            score, relevance = self._score(skill, prompt, normalized_intents)
            skill.score = score
            setattr(skill, "relevance_score", relevance)
        return self.sort(ranked)

    def top(
        self,
        registry: Any,
        prompt: str,
        intents=None,
        limit: int = 10,
    ) -> List[Any]:
        requested_limit = max(0, int(limit))
        if requested_limit == 0:
            return []

        effective_limit = min(requested_limit, self.max_selected)
        normalized_intents = [str(item).strip().lower() for item in (intents or []) if str(item).strip()]
        ranked = self.rank(registry, prompt, normalized_intents)
        eligible = [
            skill
            for skill in ranked
            if float(getattr(skill, "relevance_score", 0.0)) >= self.minimum_score
        ]

        if not eligible:
            non_engine = [
                skill
                for skill in ranked
                if "engine" not in self._token_set(self._values(skill, "category"))
            ]
            fallback = non_engine or ranked
            return fallback[:1]

        selected: List[Any] = []
        selected_ids: Set[int] = set()
        requested_capabilities = [intent for intent in normalized_intents if intent != "write"]

        # Pick the best skill for each requested capability. This preserves
        # explicit secondary actions even when the main skill has a much larger
        # raw score.
        for intent in requested_capabilities:
            best = max(
                eligible,
                key=lambda skill: (
                    self._intent_affinity(skill, intent, prompt),
                    float(getattr(skill, "score", 0.0)),
                    int(getattr(skill, "priority", 0)),
                ),
            )
            affinity = self._intent_affinity(best, intent, prompt)
            if affinity < 35.0 or id(best) in selected_ids:
                continue
            selected.append(best)
            selected_ids.add(id(best))
            if len(selected) >= effective_limit:
                break

        if not selected:
            selected.append(eligible[0])
            selected_ids.add(id(eligible[0]))

        covered: Set[str] = set()
        for skill in selected:
            covered.update(self._covered_intents(skill, requested_capabilities, prompt))

        top_score = float(getattr(eligible[0], "score", 0.0))
        relative_floor = max(self.minimum_score, top_score * self.relative_floor)

        # Add only candidates that contribute a capability not already covered,
        # or that are explicitly named by the user. A specialized child skill
        # with only the same broad parent capability is therefore rejected.
        for skill in eligible:
            if len(selected) >= effective_limit:
                break
            if id(skill) in selected_ids:
                continue

            exact = self._phrase_score(
                self._normalize(prompt),
                str(getattr(skill, "name", "")),
                1.0,
            ) > 0
            capabilities = self._covered_intents(skill, requested_capabilities, prompt)
            contributes = bool(capabilities - covered)
            score = float(getattr(skill, "score", 0.0))
            if not exact and not contributes:
                continue
            if not exact and score < relative_floor and not capabilities:
                continue

            selected.append(skill)
            selected_ids.add(id(skill))
            covered.update(capabilities)

        # Preserve the global relevance order in the final router output.
        order = {id(skill): index for index, skill in enumerate(ranked)}
        selected.sort(key=lambda skill: order.get(id(skill), len(order)))
        return selected[:effective_limit]

    def by_category(self, skills, category) -> List[Any]:
        key = self._normalize(category)
        return [
            skill
            for skill in skills
            if key in map(self._normalize, self._values(skill, "category"))
        ]

    def by_action(self, skills, action) -> List[Any]:
        key = self._normalize(action)
        return [
            skill
            for skill in skills
            if key in map(self._normalize, self._values(skill, "actions"))
        ]

    def by_tag(self, skills, tag) -> List[Any]:
        key = self._normalize(tag)
        return [
            skill
            for skill in skills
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
