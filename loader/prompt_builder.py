from __future__ import annotations

import re
import sys
from pathlib import Path
from threading import RLock
from typing import Any, Dict, Iterable, List, Sequence, Tuple

try:
    from .budget_manager import BudgetManager
    from .execution_planner import ExecutionPlanner
    from .prompt_compressor import PromptCompressor
    from .resource_manager import ResourceManager
    from .resource_optimizer import ResourceOptimizer
    from .resource_scheduler import ResourceScheduler
    from .resource_selector import ResourceSelector
    from .skill_dependency import SkillDependency
    from .skill_router import SkillRouter
    from .token_estimator import TokenEstimator
except ImportError:
    from budget_manager import BudgetManager
    from execution_planner import ExecutionPlanner
    from prompt_compressor import PromptCompressor
    from resource_manager import ResourceManager
    from resource_optimizer import ResourceOptimizer
    from resource_scheduler import ResourceScheduler
    from resource_selector import ResourceSelector
    from skill_dependency import SkillDependency
    from skill_router import SkillRouter
    from token_estimator import TokenEstimator


class PromptBuilder:
    """Builds a compact prompt from dynamically discovered skill resources.

    Skill files stay authoritative, but front matter, escaped Markdown, repeated
    boilerplate, and low-value exhaustive lists are removed before assembly.
    Whole compact skill blocks are included or omitted; a skill is never cut in
    the middle by the global character budget.
    """

    DEFAULT_MAX_CHARACTERS = 12000
    DEFAULT_TOKEN_LIMIT = 32000
    MAX_ACTIVE_SKILLS = 3
    MAX_SKILL_BLOCK_CHARACTERS = 1300
    MIN_SKILL_BLOCK_CHARACTERS = 260
    SKILL_BUDGET_RATIO = 0.35

    METADATA_KEYS = {
        "name",
        "description",
        "version",
        "author",
        "category",
        "categories",
        "priority",
        "enabled",
        "tags",
        "actions",
        "dependencies",
        "aliases",
    }

    HIGH_VALUE_HEADINGS = (
        "role",
        "primary objective",
        "objective",
        "instruction",
        "requirement",
        "writing rule",
        "rules",
        "preserve",
        "do not",
        "never",
        "output",
        "output goal",
        "quality check",
        "self review",
        "workflow",
        "structure",
        "tone",
        "style",
        "accuracy",
        "safety",
        "constraints",
    )

    LOW_VALUE_HEADINGS = (
        "automatic detection",
        "supported content",
        "supported document",
        "supported task",
        "email types",
        "action verbs",
        "summary types",
        "summary length",
        "language detection",
        "audience detection",
        "common tasks",
        "prompt types",
    )

    _FRONT_MATTER = re.compile(
        r"(?s)^\s*\\?---\s*\n.*?\n\\?---\s*(?:\n|$)"
    )
    _HEADING = re.compile(r"(?m)^\s*\\?(#{1,6})\s+(.+?)\s*$")
    _ESCAPED_MARKDOWN = re.compile(r"(?m)^(\s*)\\([#>*+\-])")
    _METADATA_LINE = re.compile(
        r"^\s*([A-Za-z][A-Za-z _-]{0,30})\s*:\s*(.*?)\s*$"
    )
    _GENERATED_REQUEST = re.compile(
        r"(?is)#\s*USER REQUEST\s*\n(.*?)(?=\n#\s*OPERATING RULES\b|\Z)"
    )
    _TRANSLATION_TARGET = re.compile(
        r"(?is)\btranslate\b(?:(?![:\n]).){0,120}?\b(?:into|to|in)\s+"
        r"([A-Za-z][A-Za-zÀ-ÿ]*(?:[ -][A-Za-z][A-Za-zÀ-ÿ]*){0,3})"
        r"(?=\s*(?:[:;,.!\n]|\b(?:and|then|while|but|without|with|only)\b|$))"
    )
    _EXPLANATION_CUES = re.compile(
        r"(?i)\b(explain|explanation|translation notes?|show both|include (?:the )?original|"
        r"source and translation|bilingual|side[- ]by[- ]side|commentary)\b"
    )
    _REPORT_CUES = re.compile(
        r"(?i)\b(report|explain(?: the)? changes|list (?:the )?changes|track changes|"
        r"show corrections|editing notes?|feedback)\b"
    )
    _ANALYSIS_ONLY_CUES = re.compile(
        r"(?i)\b(without rewriting|do not rewrite|don't rewrite|only analyze|analysis only|"
        r"recommend improvements without changing)\b"
    )
    _EMAIL_COUNT = re.compile(
        r"(?i)\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)[ -]+emails?\b"
    )
    _NUMBER_WORDS = {
        "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    }

    def __init__(
        self,
        router: SkillRouter,
        max_characters: int = DEFAULT_MAX_CHARACTERS,
        token_limit: int = DEFAULT_TOKEN_LIMIT,
    ) -> None:
        self.router = router
        self.registry = router.registry
        self.intent_classifier = router.classifier

        self.dependency = SkillDependency(self.registry)
        self.planner = ExecutionPlanner(self.registry)
        self.selector = ResourceSelector(self.registry)
        self.scheduler = ResourceScheduler()
        self.resource_optimizer = ResourceOptimizer()
        self.resource_manager = ResourceManager()
        self.compressor = PromptCompressor()
        self.budget = BudgetManager(max_characters=max(1, int(max_characters)))
        self.token_estimator = TokenEstimator()

        self.token_limit = max(1, int(token_limit))
        self._lock = RLock()
        self._last_diagnostics: Dict[str, Any] = {}

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    @staticmethod
    def _text(value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @staticmethod
    def _skill_name(skill: Any) -> str:
        return str(getattr(skill, "name", "")).strip()

    @staticmethod
    def _path_key(path: Any) -> str:
        try:
            return str(Path(path).resolve()).lower()
        except Exception:
            return str(path).lower()

    @staticmethod
    def _skill_score(skill: Any) -> float:
        try:
            return float(getattr(skill, "score", 0.0))
        except (TypeError, ValueError):
            return 0.0

    def _classify(self, prompt: str) -> Dict[str, Any]:
        data = self.intent_classifier.extract(prompt)
        if not isinstance(data, dict):
            return {"primary": "general", "intents": []}

        intents = data.get("intents", [])
        if isinstance(intents, str):
            intents = [intents]
        elif not isinstance(intents, list):
            intents = list(intents or [])

        normalized = dict(data)
        normalized["intents"] = [
            str(intent).strip()
            for intent in intents
            if str(intent).strip()
        ]
        normalized.setdefault(
            "primary",
            normalized["intents"][0] if normalized["intents"] else "general",
        )
        return normalized

    def _order_planned(
        self,
        routed: Sequence[Any],
        planned: Sequence[Any],
    ) -> List[Any]:
        by_name = {
            self._skill_name(skill).lower(): skill
            for skill in planned
            if self._skill_name(skill)
        }
        ordered: List[Any] = []
        seen = set()

        # Directly routed skills remain in relevance order.
        for skill in routed:
            key = self._skill_name(skill).lower()
            selected = by_name.get(key, skill)
            if key and key not in seen:
                seen.add(key)
                ordered.append(selected)

        # Relevant dependencies follow the directly routed skills.
        remaining = [
            skill
            for skill in planned
            if self._skill_name(skill).lower() not in seen
        ]
        remaining.sort(
            key=lambda skill: (
                -self._skill_score(skill),
                -float(getattr(skill, "relevance_score", 0.0)),
                -int(getattr(skill, "priority", 0)),
                self._skill_name(skill).lower(),
            )
        )
        ordered.extend(remaining)
        return ordered[: self.MAX_ACTIVE_SKILLS]

    def _plan(self, prompt: str) -> Tuple[List[Any], List[Any], List[str]]:
        routed = list(self.router.route(prompt))
        errors: List[str] = []

        try:
            planned = list(self.planner.plan(routed))
        except Exception as ex:
            errors.append(f"ExecutionPlanner: {ex}")
            self._log("[PromptBuilder] ExecutionPlanner fallback:", ex)
            planned = self.dependency.resolve_all(routed)

        planned = self._order_planned(routed, planned)
        return routed, planned, errors

    def _load_resources(
        self,
        skills: Sequence[Any],
    ) -> Tuple[List[Dict[str, Any]], List[str], List[str]]:
        errors: List[str] = []
        selected = list(self.selector.select(skills))
        optimized = list(self.resource_optimizer.optimize(selected))
        scheduled = list(self.scheduler.sort(optimized))

        try:
            loaded = list(self.resource_manager.load(scheduled))
        except Exception as ex:
            errors.append(f"ResourceManager: {ex}")
            self._log("[PromptBuilder] Resource loading failed:", ex)
            loaded = []

        return loaded, [str(path) for path in scheduled], errors

    def _intent_section(self, intents: Dict[str, Any]) -> str:
        values = intents.get("intents", [])
        if not values:
            primary = self._text(intents.get("primary"))
            values = [primary] if primary and primary != "general" else []
        if not values:
            return ""
        lines = ["# DETECTED INTENTS"]
        lines.extend(f"- {value}" for value in values)
        return "\n".join(lines)

    def _context_section(self, context: str) -> str:
        context = self._text(context)
        return f"# CONTEXT\n{context}" if context else ""

    @classmethod
    def _sanitize_request(cls, prompt: str) -> Tuple[str, bool]:
        """Normalize a request and unwrap a previously generated prompt safely.

        The frontend should send only the current composer text. If a complete
        generated skill prompt is accidentally sent back, keep only its last
        USER REQUEST section rather than recursively nesting all skill text.
        Ordinary multi-paragraph user content is preserved exactly.
        """
        text = str(prompt or "").replace("\r\n", "\n").replace("\r", "\n")
        text = "".join(
            char for char in text
            if char in "\n\t" or ord(char) >= 32
        ).strip()
        looks_generated = (
            "# ACTIVE SKILLS" in text
            and "# USER REQUEST" in text
            and "# OPERATING RULES" in text
        )
        if looks_generated:
            matches = cls._GENERATED_REQUEST.findall(text)
            if matches:
                return matches[-1].strip(), True
        return text, False

    @classmethod
    def _translation_target_language(cls, prompt: str) -> str:
        match = cls._TRANSLATION_TARGET.search(str(prompt or ""))
        if not match:
            return ""
        target = re.sub(r"\s+", " ", match.group(1)).strip(" .,:;-\t\n")
        target = re.split(
            r"(?i)\b(?:and|then|while|but|without|with|only|please)\b",
            target,
            maxsplit=1,
        )[0].strip()
        blocked = {
            "the", "this", "that", "text", "sentence", "paragraph",
            "content", "language", "following",
        }
        if not target or target.lower() in blocked:
            return ""
        return target

    @classmethod
    def _requested_email_count(cls, prompt: str) -> int | None:
        match = cls._EMAIL_COUNT.search(str(prompt or ""))
        if not match:
            return None
        value = match.group(1).lower()
        if value.isdigit():
            count = int(value)
        else:
            count = cls._NUMBER_WORDS.get(value, 0)
        return count if 1 <= count <= 100 else None

    @classmethod
    def _task_contract(cls, prompt: str, intents: Dict[str, Any]) -> str:
        intent_values = {
            str(value).strip().lower()
            for value in intents.get("intents", [])
            if str(value).strip()
        }
        text = str(prompt or "")
        rules: List[str] = []

        if "translate" in intent_values:
            target = cls._translation_target_language(text)
            target_label = target or "the explicitly requested target language"
            rules.append(f"Translate all human-readable source text into {target_label}.")
            if not cls._EXPLANATION_CUES.search(text):
                rules.extend([
                    f"Return only the {target_label} translation.",
                    "Do not repeat the source text or add an explanation.",
                    "Do not answer in the source language except for names, code, URLs, and terms that must remain unchanged.",
                ])

        email_count = cls._requested_email_count(text)
        if email_count is not None and "email" in intent_values:
            rules.append(f"Produce exactly {email_count} complete email{'s' if email_count != 1 else ''}.")

        if "tone" in intent_values and cls._ANALYSIS_ONLY_CUES.search(text):
            rules.append("Analyze and recommend only; do not rewrite the supplied text.")

        if "proofread" in intent_values and not cls._REPORT_CUES.search(text):
            rules.append("Return the corrected text itself, not an editing report or list of changes.")

        if "resume" in intent_values:
            rules.append("Do not invent years of experience, employers, metrics, certifications, or achievements not supplied by the user.")

        if not rules:
            return ""
        lines = ["# TASK OUTPUT CONTRACT"]
        lines.extend(f"- {rule}" for rule in rules)
        return "\n".join(lines)

    def _request_section(self, prompt: str) -> str:
        return f"# USER REQUEST\n{self._text(prompt)}"

    @staticmethod
    def _operating_rules() -> str:
        return (
            "# OPERATING RULES\n"
            "Use only the relevant active skills. Follow the TASK OUTPUT CONTRACT "
            "exactly when present. Preserve the user's intent. Do not invent facts "
            "or missing details. Return the requested final output rather than a "
            "review report unless the user asks for one."
        )

    def _build_tail(
        self,
        prompt: str,
        intents: Dict[str, Any],
        context: str,
    ) -> str:
        request = self.compressor.compress(self._request_section(prompt))
        rules = self.compressor.compress(self._operating_rules())
        intent_section = self.compressor.compress(self._intent_section(intents))
        contract_section = self.compressor.compress(self._task_contract(prompt, intents))
        context_section = self.compressor.compress(self._context_section(context))

        fixed_parts = [
            part for part in (intent_section, contract_section, request, rules) if part
        ]
        fixed = "\n\n".join(fixed_parts)
        if len(fixed) >= self.budget.max_characters:
            # Preserve the complete user request and rules; omit optional intent
            # information before ever trimming the request.
            fixed = "\n\n".join(
                part for part in (contract_section, request, rules) if part
            )
            if len(fixed) >= self.budget.max_characters:
                return self._trim_at_boundary(fixed, self.budget.max_characters)

        if not context_section:
            return fixed

        remaining = self.budget.max_characters - len(fixed) - 2
        if remaining <= 0:
            return fixed
        context_section = self._trim_at_boundary(context_section, remaining)
        return "\n\n".join(
            part
            for part in (intent_section, contract_section, context_section, request, rules)
            if part
        )

    @classmethod
    def _strip_front_matter(cls, text: str) -> str:
        cleaned = text.lstrip("\ufeff")
        cleaned = cls._FRONT_MATTER.sub("", cleaned, count=1)
        return cleaned.strip()

    @classmethod
    def _unescape_markdown(cls, text: str) -> str:
        text = cls._ESCAPED_MARKDOWN.sub(r"\1\2", text)
        text = re.sub(r"(?m)^\s*\\?---\s*$", "", text)
        return text

    @classmethod
    def _strip_leading_metadata(cls, text: str) -> str:
        lines = text.splitlines()
        output: List[str] = []
        scanning = True
        for index, line in enumerate(lines):
            stripped = line.strip()
            if scanning and not stripped:
                continue
            if scanning and cls._HEADING.match(line):
                scanning = False
            if scanning and index < 40:
                match = cls._METADATA_LINE.match(line)
                if match and match.group(1).strip().lower() in cls.METADATA_KEYS:
                    continue
            scanning = False
            output.append(line)
        return "\n".join(output).strip()

    @staticmethod
    def _heading_key(value: str) -> str:
        text = re.sub(r"[^a-z0-9 ]+", " ", value.lower())
        return re.sub(r"\s+", " ", text).strip()

    @classmethod
    def _section_priority(cls, heading: str) -> int:
        key = cls._heading_key(heading)
        if any(term in key for term in cls.LOW_VALUE_HEADINGS):
            return -1

        critical = (
            "role",
            "primary objective",
            "objective",
            "instruction",
            "requirement",
            "writing rule",
            "rules",
            "preserve",
            "do not",
            "never",
            "constraints",
            "safety",
            "output goal",
        )
        task_specific = (
            "structure",
            "workflow",
            "optimization",
            "tone conversion",
            "response style",
            "output",
            "style",
            "tone",
            "procedure",
            "process",
        )
        validation = (
            "quality check",
            "self review",
            "validation",
            "accuracy",
            "check for",
        )

        if any(term in key for term in critical):
            return 5
        if any(term in key for term in task_specific):
            return 4
        if any(term in key for term in validation):
            return 2
        return 1

    @classmethod
    def _split_sections(cls, text: str) -> Tuple[str, List[Tuple[str, str]]]:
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

    @staticmethod
    def _dedupe_lines(text: str) -> str:
        """Remove blank/separator noise and duplicate lines within one section."""
        result: List[str] = []
        seen = set()
        for line in str(text or "").splitlines():
            stripped = line.strip()
            if not stripped or stripped in {"---", "\\---"}:
                continue
            key = re.sub(r"\s+", " ", stripped.lower())
            if key in seen:
                continue
            seen.add(key)
            result.append(stripped)
        return "\n".join(result).strip()

    @classmethod
    def _clean_section_body(cls, text: str, priority: int) -> str:
        cleaned = cls._dedupe_lines(text)
        if not cleaned:
            return ""

        limits = {5: 10, 4: 9, 2: 6, 1: 5}
        max_lines = limits.get(priority, 5)
        lines = cleaned.splitlines()
        return "\n".join(lines[:max_lines]).strip()

    @staticmethod
    def _trim_at_boundary(text: str, limit: int) -> str:
        text = str(text or "").strip()
        limit = max(0, int(limit))
        if not text or limit <= 0:
            return ""
        if len(text) <= limit:
            return text

        candidate = text[:limit]
        boundaries = [
            candidate.rfind("\n"),
            candidate.rfind(". "),
            candidate.rfind("! "),
            candidate.rfind("? "),
        ]
        cut = max(boundaries)
        if cut < int(limit * 0.55):
            cut = candidate.rfind(" ")
        if cut <= 0:
            return ""
        return candidate[: cut + (1 if candidate[cut:cut + 1] in ".!?" else 0)].rstrip()

    @classmethod
    def _fit_complete_lines(cls, block: str, limit: int) -> str:
        """Fit a block without cutting a line, sentence, or Markdown heading."""
        block = str(block or "").strip()
        limit = max(0, int(limit))
        if not block or limit <= 0:
            return ""
        if len(block) <= limit:
            return block

        lines = block.splitlines()
        fitted: List[str] = []
        used = 0
        for line in lines:
            required = len(line) + (1 if fitted else 0)
            if used + required > limit:
                break
            fitted.append(line)
            used += required

        # A section heading without at least one instruction line is not useful.
        if fitted and fitted[0].startswith("### ") and len(fitted) < 2:
            return ""
        return "\n".join(fitted).strip()

    def _compact_skill_text(
        self,
        skill: Any,
        raw_text: str,
        limit: int,
    ) -> str:
        text = self._strip_front_matter(raw_text)
        text = self._unescape_markdown(text)
        text = self._strip_leading_metadata(text)

        description = self._text(getattr(skill, "description", ""))
        intro, sections = self._split_sections(text)
        candidates: List[Tuple[int, int, str]] = []

        if description:
            candidates.append((-2, 6, self._dedupe_lines(description)))
        if intro:
            cleaned_intro = self._clean_section_body(intro, 3)
            if cleaned_intro:
                candidates.append((-1, 3, cleaned_intro))

        for index, (heading, body) in enumerate(sections):
            priority = self._section_priority(heading)
            if priority < 0:
                continue
            cleaned_body = self._clean_section_body(body, priority)
            if not cleaned_body:
                continue
            candidates.append((index, priority, f"### {heading}\n{cleaned_body}"))

        # Choose the most useful complete sections, then restore their original
        # document order so the final instructions remain coherent.
        chosen: List[Tuple[int, str]] = []
        remaining = max(0, int(limit))
        for index, _priority, block in sorted(
            candidates,
            key=lambda item: (-item[1], item[0]),
        ):
            separator = 2 if chosen else 0
            available = remaining - separator
            fitted = self._fit_complete_lines(block, available)
            if not fitted:
                continue
            chosen.append((index, fitted))
            remaining -= len(fitted) + separator
            if remaining < 80:
                break

        chosen.sort(key=lambda item: item[0])
        return self.compressor.compress("\n\n".join(block for _, block in chosen))

    def _resource_sections(
        self,
        skills: Sequence[Any],
        resources: Sequence[Dict[str, Any]],
        available: int,
    ) -> Tuple[str, List[str], List[str]]:
        if available <= 0 or not skills or not resources:
            return "", [], [self._skill_name(skill) for skill in skills]

        by_path = {
            self._path_key(resource.get("path")): resource
            for resource in resources
            if resource.get("path") is not None
        }

        active = list(skills[: self.MAX_ACTIVE_SKILLS])
        header = "# ACTIVE SKILLS"
        remaining = available - len(header)
        if remaining <= 0:
            return "", [], [self._skill_name(skill) for skill in active]

        parts = [header]
        included: List[str] = []
        omitted: List[str] = []

        count = max(1, len(active))
        per_skill = max(
            self.MIN_SKILL_BLOCK_CHARACTERS,
            min(self.MAX_SKILL_BLOCK_CHARACTERS, remaining // count - 32),
        )

        for skill in active:
            name = self._skill_name(skill) or "SKILL"
            resource = by_path.get(self._path_key(getattr(skill, "path", "")))
            raw_text = self._text(resource.get("text")) if resource else ""
            if not raw_text:
                omitted.append(name)
                continue

            heading = f"## {name}"
            allowed = min(per_skill, remaining - len(heading) - 3)
            if allowed < self.MIN_SKILL_BLOCK_CHARACTERS:
                omitted.append(name)
                continue

            compact = self._compact_skill_text(skill, raw_text, allowed)
            block = f"{heading}\n{compact}" if compact else ""
            required = len(block) + 2
            if not block or required > remaining:
                omitted.append(name)
                continue

            parts.append(block)
            remaining -= required
            included.append(name)

        if not included:
            return "", [], omitted
        return "\n\n".join(parts), included, omitted

    def _assemble_prepared(
        self,
        prompt: str,
        intents: Dict[str, Any],
        skills: Sequence[Any],
        resources: Sequence[Dict[str, Any]],
        context: str,
    ) -> Tuple[str, List[str], List[str]]:
        tail = self._build_tail(prompt, intents, context)
        total_available = max(0, self.budget.max_characters - len(tail) - 2)
        skill_cap = min(
            total_available,
            int(self.budget.max_characters * self.SKILL_BUDGET_RATIO),
        )
        resource_block, included, omitted = self._resource_sections(
            skills,
            resources,
            skill_cap,
        )

        parts = [part for part in (resource_block, tail) if part]
        assembled = self.compressor.compress("\n\n".join(parts))

        # The resource block is already budgeted. If compression or unusual
        # input still exceeds the limit, drop complete skill blocks from the end
        # instead of truncating the user request.
        if len(assembled) > self.budget.max_characters and resource_block:
            kept = list(included)
            while kept and len(assembled) > self.budget.max_characters:
                removed = kept.pop()
                omitted.append(removed)
                filtered_skills = [
                    skill
                    for skill in skills
                    if self._skill_name(skill) in kept
                ]
                resource_block, kept, _ = self._resource_sections(
                    filtered_skills,
                    resources,
                    skill_cap,
                )
                assembled = self.compressor.compress(
                    "\n\n".join(part for part in (resource_block, tail) if part)
                )
            included = kept

        return assembled, included, list(dict.fromkeys(omitted))

    def _build(self, prompt: str, context: str) -> str:
        original_prompt, request_isolated = self._sanitize_request(prompt)
        original_context = self._text(context)
        intents = self._classify(original_prompt)
        routed, planned, planning_errors = self._plan(original_prompt)
        resources, resource_paths, resource_errors = self._load_resources(planned)

        assembled, included, omitted = self._assemble_prepared(
            original_prompt,
            intents,
            planned,
            resources,
            original_context,
        )

        routed_details = [
            {
                "name": self._skill_name(skill),
                "score": getattr(skill, "score", 0.0),
                "relevance_score": getattr(skill, "relevance_score", 0.0),
            }
            for skill in routed
        ]
        routed_names = {item["name"].lower() for item in routed_details}
        dependency_added = [
            self._skill_name(skill)
            for skill in planned
            if self._skill_name(skill).lower() not in routed_names
        ]

        requested_intents = [
            str(value).strip().lower()
            for value in intents.get("intents", [])
            if str(value).strip()
        ]
        selection_reasons: List[Dict[str, Any]] = []
        ranker = getattr(self.router, "ranker", None)
        for skill in routed:
            matched: List[str] = []
            affinity = getattr(ranker, "_intent_affinity", None)
            if callable(affinity):
                for intent in requested_intents:
                    if intent == "write":
                        continue
                    try:
                        if float(affinity(skill, intent, original_prompt)) >= 35.0:
                            matched.append(intent)
                    except Exception:
                        pass
            selection_reasons.append({
                "name": self._skill_name(skill),
                "source": "direct_route",
                "matched_intents": matched,
                "score": getattr(skill, "score", 0.0),
                "relevance_score": getattr(skill, "relevance_score", 0.0),
            })
        for skill in planned:
            name = self._skill_name(skill)
            if name.lower() in routed_names:
                continue
            selection_reasons.append({
                "name": name,
                "source": "dependency",
                "matched_intents": [],
                "score": getattr(skill, "score", 0.0),
                "relevance_score": getattr(skill, "relevance_score", 0.0),
            })

        rejected_candidates: List[Dict[str, Any]] = []
        minimum = float(getattr(ranker, "minimum_score", 0.0)) if ranker else 0.0
        selected_names = {self._skill_name(skill).lower() for skill in planned}
        for candidate in self.registry.enabled():
            name = self._skill_name(candidate)
            if not name or name.lower() in selected_names:
                continue
            relevance = float(getattr(candidate, "relevance_score", 0.0) or 0.0)
            if relevance < minimum:
                continue
            rejected_candidates.append({
                "name": name,
                "score": float(getattr(candidate, "score", 0.0) or 0.0),
                "relevance_score": relevance,
                "reason": "not_selected_or_redundant",
            })
        rejected_candidates.sort(
            key=lambda item: (-item["score"], item["name"].lower())
        )

        self._last_diagnostics = {
            "intents": intents,
            "translation_target": self._translation_target_language(original_prompt),
            "requested_email_count": self._requested_email_count(original_prompt),
            "task_output_contract": self._task_contract(original_prompt, intents),
            "request_isolated_from_generated_prompt": request_isolated,
            "routed_skills": routed_details,
            "selection_reasons": selection_reasons,
            "rejected_candidates": rejected_candidates[:12],
            "skills": [self._skill_name(skill) for skill in planned],
            "dependency_added_skills": dependency_added,
            "included_skills": included,
            "omitted_skills": omitted,
            "resources": resource_paths,
            "resource_count": len(resources),
            "characters": len(assembled),
            "budget": self.budget.usage(assembled),
            "tokens": self.token_estimator.diagnostics(
                assembled,
                self.token_limit,
            ),
            "errors": planning_errors + resource_errors,
        }
        return assembled

    def build(self, prompt: str, context: str = "") -> str:
        with self._lock:
            return self._build(prompt, context)

    def _assemble(
        self,
        prompt: str,
        intents: Dict[str, Any],
        skills: Iterable[Any],
        context: str,
    ) -> str:
        with self._lock:
            planned = list(skills)[: self.MAX_ACTIVE_SKILLS]
            resources, _, _ = self._load_resources(planned)
            assembled, _, _ = self._assemble_prepared(
                self._text(prompt),
                intents,
                planned,
                resources,
                self._text(context),
            )
            return assembled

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

    def clear(self) -> None:
        with self._lock:
            self.resource_manager.clear()
            self._last_diagnostics = {}

    def __call__(self, prompt: str, context: str = "") -> str:
        return self.build(prompt, context)

    def __repr__(self) -> str:
        return (
            "<PromptBuilder "
            f"skills={len(self.router.registry)} "
            f"budget={self.budget.max_characters} "
            f"max_active={self.MAX_ACTIVE_SKILLS}>"
        )
