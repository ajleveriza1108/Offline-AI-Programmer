from __future__ import annotations

import re
import sys
from collections import OrderedDict
from typing import Dict, Iterable, List, Pattern, Sequence, Tuple


class IntentClassifier:
    """Context-aware multi-intent classifier used by the skill router.

    The classifier uses bounded regular expressions instead of substring checks,
    so terms inside unrelated phrases do not activate the wrong capability. For
    example, ``POST /generate`` is treated as an API endpoint, ``resume summary``
    is treated as resume writing, and a generic ``message`` is not automatically
    treated as an email.
    """

    DOMAIN_PATTERNS: "OrderedDict[str, Tuple[str, ...]]" = OrderedDict(
        [
            (
                "api",
                (
                    r"\b(?:api|endpoint|request body|response body|response schema|http method)\b",
                    r"\b(?:GET|POST|PUT|PATCH|DELETE|OPTIONS|HEAD)\s+/[A-Za-z0-9_./{}:-]*",
                ),
            ),
            (
                "resume",
                (
                    r"\b(?:resume|curriculum vitae|cv)\b",
                    r"\bats[- ]friendly\b",
                    r"\b(?:career|professional)\s+(?:profile|summary)\b",
                ),
            ),
            (
                "cover_letter",
                (r"\b(?:cover letter|application letter)\b",),
            ),
            (
                "email",
                (
                    r"\b(?:email|e-mail|mail)\b",
                    r"\b(?:reply|respond)\s+to\s+(?:the|an?|this)?\s*(?:email|mail)\b",
                ),
            ),
            (
                "sop",
                (
                    r"\bstandard operating procedure\b",
                    r"\bsop\b",
                    r"\boperating procedure\b",
                ),
            ),
            (
                "workflow",
                (
                    r"\bworkflow\b",
                    r"\bprocess flow\b",
                    r"\b(?:handoff|approval)\s+(?:process|flow)\b",
                ),
            ),
            (
                "documentation",
                (
                    r"\bdocumentation\b",
                    r"\b(?:user|installation|configuration|deployment|developer|technical)\s+(?:manual|guide|documentation)\b",
                    r"\b(?:readme|sdk docs|api docs)\b",
                ),
            ),
            (
                "blog",
                (
                    r"\bblog(?:\s+post)?\b",
                    r"\b(?:write|create|draft|generate|rewrite)\s+(?:an?\s+)?(?:seo[- ]friendly\s+)?article\b",
                ),
            ),
            (
                "story",
                (
                    r"\b(?:short story|story|fiction|novel|novella|flash fiction)\b",
                    r"\bscience[- ]fiction\b",
                ),
            ),
            (
                "report",
                (
                    r"\b(?:monthly|annual|weekly|incident|status|progress)\s+report\b",
                    r"\b(?:write|create|draft|generate|prepare)\s+(?:an?\s+)?report\b",
                ),
            ),
            (
                "proposal",
                (
                    r"\b(?:business|project|grant|sales|partnership)?\s*proposal\b",
                ),
            ),
            ("business_plan", (r"\bbusiness plan\b",)),
            (
                "marketing",
                (
                    r"\b(?:marketing|advertisement|ad copy|sales copy|campaign copy)\b",
                    r"\bproduct description\b",
                ),
            ),
            (
                "research",
                (
                    r"\b(?:research paper|literature review|thesis|dissertation|academic research)\b",
                    r"\bcitations?\b",
                ),
            ),
            (
                "seo",
                (
                    r"\bseo\b",
                    r"\bsearch engine optimi[sz](?:e|ed|ation)\b",
                    r"\bkeyword (?:research|optimization|placement)\b",
                ),
            ),
            (
                "prompt_engineering",
                (
                    r"\b(?:write|create|draft|design|improve|rewrite|optimi[sz]e|debug)\s+(?:an?\s+)?(?:ai\s+)?prompt\b",
                    r"\b(?:system|instruction|role|few[- ]shot|zero[- ]shot) prompt\b",
                    r"\bprompt engineering\b",
                ),
            ),
            (
                "training",
                (
                    r"\b(?:training manual|training material|onboarding guide|lesson plan)\b",
                ),
            ),
            (
                "sermon",
                (
                    r"\b(?:sermon|homily|preaching outline)\b",
                    r"\b(?:bible|biblical)\s+(?:study|message|outline)\b",
                ),
            ),
        ]
    )

    ACTION_PATTERNS: "OrderedDict[str, Tuple[str, ...]]" = OrderedDict(
        [
            ("translate", (r"\btranslat(?:e|ed|ing|ion)\b", r"\bconvert (?:this|the text) (?:to|into)\b")),
            ("proofread", (r"\bproofread\b", r"\b(?:fix|correct|check)\s+(?:the\s+)?(?:grammar|spelling|punctuation)\b", r"\bgrammar check\b")),
            ("rewrite", (r"\brewrite\b", r"\brephrase\b", r"\bparaphrase\b")),
            ("summarize", (r"\bsummari[sz]e\b", r"\btl;?dr\b", r"\bkey points\b", r"\bbrief overview of\b")),
            ("expand", (r"\bexpand\b", r"\belaborate\b", r"\blengthen\b")),
            ("shorten", (r"\bshorten\b", r"\bcondense\b", r"\bmake (?:it|this) (?:more )?concise\b")),
            ("simplify", (r"\bsimplify\b", r"\bplain english\b", r"\beasy to understand\b")),
            ("tone", (r"\b(?:tone|empathetic|warm|friendly|formal|casual|persuasive)\b",)),
            ("write", (r"\b(?:write|create|generate|draft|compose|prepare)\b",)),
        ]
    )

    # Backward-compatible public table names used by older diagnostics/tools.
    INTENTS = DOMAIN_PATTERNS
    ACTIONS = ACTION_PATTERNS

    PRIMARY_ORDER: Tuple[str, ...] = (
        "translate",
        "proofread",
        "rewrite",
        "summarize",
        "api",
        "resume",
        "cover_letter",
        "email",
        "sop",
        "workflow",
        "documentation",
        "blog",
        "story",
        "report",
        "proposal",
        "business_plan",
        "marketing",
        "research",
        "seo",
        "prompt_engineering",
        "training",
        "sermon",
        "tone",
        "expand",
        "shorten",
        "simplify",
        "write",
    )

    _RESUME_SUMMARY = re.compile(
        r"\b(?:resume|cv|career|professional)\s+(?:profile|summary)\b",
        re.IGNORECASE,
    )
    _HTTP_METHOD_PATH = re.compile(
        r"\b(?:GET|POST|PUT|PATCH|DELETE|OPTIONS|HEAD)\s+/[A-Za-z0-9_./{}:-]*",
        re.IGNORECASE,
    )

    def __init__(self) -> None:
        self._compiled_domains = self._compile(self.DOMAIN_PATTERNS)
        self._compiled_actions = self._compile(self.ACTION_PATTERNS)

    @staticmethod
    def _compile(
        table: "OrderedDict[str, Tuple[str, ...]]",
    ) -> Dict[str, Tuple[Pattern[str], ...]]:
        return {
            intent: tuple(re.compile(pattern, re.IGNORECASE) for pattern in patterns)
            for intent, patterns in table.items()
        }

    @staticmethod
    def _normalize_prompt(prompt: str) -> str:
        return re.sub(r"\s+", " ", str(prompt or "")).strip()

    @staticmethod
    def _matched_length(text: str, patterns: Sequence[Pattern[str]]) -> int:
        total = 0
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                total += max(1, len(match.group(0)))
        return total

    def score(self, prompt: str) -> Dict[str, int]:
        text = self._normalize_prompt(prompt)
        scores: Dict[str, int] = {}

        for intent, patterns in self._compiled_domains.items():
            matched = self._matched_length(text, patterns)
            if matched:
                scores[intent] = 100 + matched

        for intent, patterns in self._compiled_actions.items():
            matched = self._matched_length(text, patterns)
            if matched:
                base = 120 if intent in {"translate", "proofread", "rewrite", "summarize"} else 70
                if intent == "write":
                    base = 20
                scores[intent] = max(scores.get(intent, 0), base + matched)

        self._apply_context_rules(text, scores)
        return dict(
            sorted(
                scores.items(),
                key=lambda item: (
                    -item[1],
                    self.PRIMARY_ORDER.index(item[0])
                    if item[0] in self.PRIMARY_ORDER
                    else len(self.PRIMARY_ORDER),
                    item[0],
                ),
            )
        )

    def _apply_context_rules(self, text: str, scores: Dict[str, int]) -> None:
        # HTTP method + path is API syntax, never a blog/social "post" signal.
        if self._HTTP_METHOD_PATH.search(text):
            scores["api"] = max(scores.get("api", 0), 180)
            scores["documentation"] = max(scores.get("documentation", 0), 120)
            if not re.search(r"\bblog\b", text, re.IGNORECASE):
                scores.pop("blog", None)

        # An SOP is also a workflow request, but article(s) may simply be the
        # object being processed rather than a request to write a blog article.
        if "sop" in scores:
            scores["workflow"] = max(scores.get("workflow", 0), 105)
            if not re.search(r"\bblog\b", text, re.IGNORECASE):
                scores.pop("blog", None)

        # "Resume summary" names a resume section; it is not summarization.
        if self._RESUME_SUMMARY.search(text):
            scores["resume"] = max(scores.get("resume", 0), 170)
            scores.pop("summarize", None)

        # A parameter named prompt does not imply prompt engineering.
        if re.search(
            r"\b(?:accepts?|takes?|receives?|parameter|field|property)\b.{0,30}\bprompt\b",
            text,
            re.IGNORECASE,
        ) and not re.search(
            r"\b(?:write|create|design|improve|rewrite|optimi[sz]e|debug)\b.{0,20}\bprompt\b",
            text,
            re.IGNORECASE,
        ):
            scores.pop("prompt_engineering", None)

        # Tone adjectives only become an intent when the user is asking for a
        # transformation or explicitly mentions tone.
        if "tone" in scores and not re.search(
            r"\b(?:tone|make|rewrite|rephrase|sound|more|less)\b",
            text,
            re.IGNORECASE,
        ):
            scores.pop("tone", None)

    def _detect(self, prompt: str, table) -> List[str]:
        """Backward-compatible bounded detector for an intent pattern table."""
        text = self._normalize_prompt(prompt)
        results: List[str] = []
        for intent, patterns in table.items():
            for pattern in patterns:
                compiled = pattern if hasattr(pattern, "search") else re.compile(str(pattern), re.IGNORECASE)
                if compiled.search(text):
                    results.append(str(intent))
                    break
        return results

    def classify(self, prompt: str) -> List[str]:
        scores = self.score(prompt)
        intents = list(scores)
        self._log(intents)
        return intents

    def primary(self, prompt: str) -> str:
        scores = self.score(prompt)
        return next(iter(scores), "general")

    def has(self, prompt: str, intent: str) -> bool:
        return str(intent).strip().lower() in self.classify(prompt)

    def diagnostics(self, prompt: str) -> Dict[str, object]:
        scores = self.score(prompt)
        intents = list(scores)
        return {
            "prompt": prompt,
            "primary": next(iter(scores), "general"),
            "intents": intents,
            "scores": scores,
        }

    @staticmethod
    def normalize(intents: Iterable[str] | str | None) -> List[str]:
        if intents is None:
            return []
        if isinstance(intents, str):
            intents = [intents]
        result: List[str] = []
        seen = set()
        for intent in intents:
            value = str(intent).strip().lower()
            if value and value not in seen:
                seen.add(value)
                result.append(value)
        return result

    def merge(self, *intent_lists: Iterable[str] | str | None) -> List[str]:
        merged: List[str] = []
        for intent_list in intent_lists:
            merged.extend(self.normalize(intent_list))
        return self.normalize(merged)

    def extract(self, prompt: str) -> Dict[str, object]:
        scores = self.score(prompt)
        intents = list(scores)
        self._log(intents)
        return {
            "primary": next(iter(scores), "general"),
            "intents": intents,
            "scores": scores,
        }

    def classify_with_scores(self, prompt: str) -> List[Tuple[str, int]]:
        return list(self.score(prompt).items())

    @staticmethod
    def _log(intents: Sequence[str]) -> None:
        print("\n========== INTENT CLASSIFIER ==========", file=sys.stderr, flush=True)
        for intent in intents:
            print(" ->", intent, file=sys.stderr, flush=True)
        if not intents:
            print(" -> general", file=sys.stderr, flush=True)
        print("=======================================\n", file=sys.stderr, flush=True)

    def __call__(self, prompt: str) -> Dict[str, object]:
        return self.extract(prompt)

    def __len__(self) -> int:
        return len(self.DOMAIN_PATTERNS) + len(self.ACTION_PATTERNS)

    def __repr__(self) -> str:
        return f"<IntentClassifier intents={len(self)}>"
