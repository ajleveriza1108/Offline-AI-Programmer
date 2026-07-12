from __future__ import annotations

import json
import re
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple


class IntentClassifier:
    """Rule-based developer intent classifier.

    The classifier provides broad, stable intent labels while the skill ranker
    performs the final filesystem-driven skill selection. It deliberately avoids
    hard-coding skill file paths.
    """

    INTENT_PATTERNS: "OrderedDict[str, Tuple[str, ...]]" = OrderedDict(
        [
            ("requirements_analysis", (
                r"\brequirements?\b", r"\bacceptance criteria\b",
                r"\bdefine scope\b", r"\bclarify (?:the )?requirements?\b",
            )),
            ("technical_planning", (
                r"\bimplementation plan\b", r"\btechnical plan\b",
                r"\bmilestones?\b", r"\bplan (?:the|this|a) (?:project|feature|implementation)\b",
            )),
            ("architecture", (
                r"\bsoftware architecture\b", r"\bsystem architecture\b",
                r"\bsolution architecture\b", r"\bcomponent boundaries?\b",
                r"\bdata flow\b", r"\bdesign the architecture\b",
            )),
            ("file_structure", (
                r"\bfile structure\b", r"\bfolder structure\b",
                r"\bdirectory tree\b", r"\bfiles? to (?:create|modify|delete|move|rename)\b",
                r"\bproject structure\b",
                r"\bfiles?\b.*\b(?:create|created|modify|modified|delete|deleted|update|updated|rename|renamed|move|moved)\b",
            )),
            ("dependency_management", (
                r"\bdependenc(?:y|ies)\b", r"\bpackage versions?\b",
                r"\bpip install\b", r"\bnpm install\b", r"\brequirements\.txt\b",
                r"\bpyproject\.toml\b", r"\bpackage\.json\b",
            )),
            ("compatibility", (
                r"\bcross[- ]platform\b", r"\bwindows\b.*\blinux\b",
                r"\bmacos\b", r"\bpower shell\b", r"\bpowershell\b",
                r"\bplatform compatibility\b", r"\bline endings?\b",
            )),
            ("documentation", (
                r"\bwrite (?:the )?(?:readme|documentation|manual)\b",
                r"\binstallation guide\b", r"\btroubleshooting guide\b",
                r"\bapi documentation\b", r"\bchangelog\b", r"\brelease notes?\b",
            )),
            ("quality_review", (
                r"\bquality review\b", r"\bfinal review\b",
                r"\bcheck completeness\b", r"\bverify (?:the )?deliverable\b",
            )),
            ("revision", (
                r"\bapply (?:only )?(?:the )?requested changes?\b",
                r"\bpreserve (?:all )?(?:existing|working) behavior\b",
                r"\brevise (?:the|this)\b", r"\bupdate without removing\b",
            )),
            ("code_generation", (
                r"\bgenerate (?:the )?(?:code|source)\b", r"\bwrite (?:the )?code\b",
                r"\bcreate (?:a )?(?:script|function|class|module|program)\b",
                r"\bimplement (?:the|this|a) (?:feature|function|class|module)\b",
                r"\bcomplete (?:rewritten )?(?:file|code)\b",
            )),
            ("code_explanation", (
                r"\bexplain (?:this|the) code\b", r"\bwalk through (?:this|the) code\b",
                r"\bline by line\b", r"\bhow does (?:this|the) (?:code|function|class) work\b",
            )),
            ("error_analysis", (
                r"\banalyze (?:this|the) (?:error|traceback|stack trace|log)\b",
                r"\bfirst meaningful error\b", r"\bterminal output\b",
                r"\bcompiler error\b", r"\bbuild log\b",
            )),
            ("debugging", (
                r"\bdebug\b", r"\bfix (?:this|the|a) (?:bug|error|exception|crash)\b",
                r"\broot cause\b", r"\bnot working\b", r"\bcrashes?\b",
                r"\btraceback\b", r"\bexception\b",
            )),
            ("code_review", (
                r"\breview (?:this|the) code\b", r"\bcode review\b",
                r"\breview (?:this|the) pull request\b", r"\bfind code issues\b",
                r"\breview\b.*\b(?:code|script|implementation|module|file)\b",
            )),
            ("refactoring", (
                r"\brefactor\b", r"\bremove duplication\b",
                r"\bsplit (?:this|the) (?:large|oversized) (?:file|module|function)\b",
                r"\bimprove (?:the )?code structure\b",
            )),
            ("testing", (
                r"\bwrite (?:unit |integration |regression |end[- ]to[- ]end )?tests?\b",
                r"\bgenerate tests?\b", r"\bcreate tests?\b", r"\btest coverage\b",
                r"\b(?:generate|create|write|add)\b.*\btests?\b",
                r"\bpytest\b", r"\bregression test\b",
            )),
            ("python", (
                r"\bpython\b", r"\.py\b", r"\bpytest\b", r"\bpathlib\b",
                r"\bpip\b", r"\bvenv\b", r"\bpyproject\.toml\b",
            )),
            ("javascript", (
                r"\bjavascript\b", r"\bnode\.?js\b", r"\bnpm\b",
                r"\bpackage\.json\b", r"\.m?js\b", r"\bpromise\b",
            )),
            ("powershell", (
                r"\bpowershell\b", r"\bpwsh\b", r"\.ps1\b",
                r"\bexecution policy\b", r"\bcmdlet\b",
            )),
            ("git", (
                r"\bgit\b", r"\bgithub\b", r"\bcommit\b", r"\bpush origin\b",
                r"\bmerge conflict\b", r"\bbranch\b", r"\bremote\b",
                r"\bgitignore\b", r"\bpull request\b",
            )),
            ("html", (
                r"\bhtml\b", r"\bsemantic markup\b", r"\bhtml form\b",
                r"\bdoctype\b", r"\bmeta tags?\b",
            )),
            ("css", (
                r"\bcss\b", r"\bflexbox\b", r"\bcss grid\b",
                r"\bmedia quer(?:y|ies)\b", r"\boverflow\b",
            )),
            ("react", (
                r"\breact\b", r"\bjsx\b", r"\buseeffect\b", r"\busestate\b",
                r"\breact hooks?\b", r"\bvite\b.*\breact\b",
            )),
            ("frontend", (
                r"\bfront[- ]?end\b", r"\buser interface\b", r"\bclient[- ]side\b",
                r"\bloading state\b", r"\bempty state\b",
            )),
            ("backend", (
                r"\bback[- ]?end\b", r"\bserver route\b", r"\bweb server\b",
                r"\brequest validation\b", r"\bbusiness logic\b",
            )),
            ("full_stack", (
                r"\bfull[- ]stack\b", r"\bend[- ]to[- ]end web\b",
                r"\bfrontend\b.*\bbackend\b", r"\breact\b.*\bapi\b.*\bdatabase\b",
            )),
            ("api", (
                r"\brest api\b", r"\bhttp api\b", r"\bapi endpoint\b", r"\bapi\b",
                r"\bstatus codes?\b", r"\bpagination\b", r"\bopenapi\b",
            )),
            ("database", (
                r"\bdatabase\b", r"\bsql\b", r"\bschema migration\b",
                r"\bindexes?\b", r"\btransactions?\b", r"\bquery plan\b",
            )),
            ("browser_debugging", (
                r"\bbrowser console\b", r"\bdevtools\b", r"\bcors\b",
                r"\bnetwork tab\b", r"\bservice worker\b", r"\bcomputed styles?\b",
            )),
            ("responsive_design", (
                r"\bresponsive\b", r"\bmobile layout\b", r"\bbreakpoints?\b",
                r"\b200 percent zoom\b", r"\bhorizontal scroll(?:ing)?\b",
            )),
            ("accessibility", (
                r"\baccessibility\b", r"\baccessible\b", r"\ba11y\b", r"\bkeyboard navigation\b",
                r"\bscreen reader\b", r"\baria\b", r"\bfocus management\b",
                r"\bwcag\b",
            )),
            ("web_security", (
                r"\bweb security\b", r"\bxss\b", r"\bcsrf\b",
                r"\bsecure\b.*\b(?:api|web|upload|login|session)\b",
                r"\bauthorization\b", r"\bauthentication\b", r"\bsession security\b",
                r"\bfile upload\b.*\bsecurity\b",
            )),
            ("deployment", (
                r"\bdeploy\b", r"\bdeployment\b", r"\bproduction build\b",
                r"\breverse proxy\b", r"\bhttps\b", r"\bhealth check\b",
                r"\brollback\b",
            )),
            ("prompt_creation", (
                r"\bwrite (?:a|the) prompt\b", r"\bcreate (?:a|the) prompt\b",
                r"\bdesign (?:a|the) prompt\b", r"\breusable prompt\b",
            )),
            ("prompt_refinement", (
                r"\brefine (?:this|the) prompt\b", r"\bimprove (?:this|the) prompt\b",
                r"\brewrite (?:this|the) prompt\b", r"\bremove ambiguity\b.*\bprompt\b",
                r"\b(?:refine|improve|rewrite)\b.*\bprompt\b",
            )),
            ("system_prompt", (
                r"\bsystem prompt\b", r"\bsystem instructions?\b",
                r"\bdesign assistant behavior\b", r"\bcreate model policy\b",
            )),
            ("task_decomposition", (
                r"\bdecompose (?:this|the) task\b", r"\bbreak (?:this|the) task down\b",
                r"\bcreate subtasks?\b", r"\btask decomposition\b",
                r"\bdecompose\b", r"\bsubtasks?\b",
            )),
            ("persona_design", (
                r"\bdesign (?:a|the) persona\b", r"\bcreate (?:an|the) expert persona\b",
                r"\bpersona prompt\b", r"\bassistant personality\b",
                r"\bexpert persona\b", r"\bdesign\b.*\bpersona\b",
            )),
            ("context_building", (
                r"\bbuild (?:the )?context\b", r"\borganize (?:the )?context\b",
                r"\bcontext window\b", r"\bselect relevant context\b",
                r"\bcompress context\b", r"\bmodel context\b",
                r"\b(?:select|organize|compress)\b.*\bcontext\b",
            )),
            ("few_shot", (
                r"\bfew[- ]shot\b", r"\binput[- ]output examples?\b",
                r"\bprompt demonstrations?\b",
            )),
            ("structured_output", (
                r"\bstructured output\b", r"\bjson schema\b",
                r"\bstrict json\b", r"\boutput schema\b",
                r"\byaml output\b",
            )),
            ("prompt_evaluation", (
                r"\bevaluate (?:this|the) prompt\b", r"\bscore (?:this|the) prompt\b",
                r"\bprompt quality\b", r"\breview (?:this|the) prompt\b",
            )),
            ("prompt_testing", (
                r"\btest (?:this|the) prompt\b", r"\bprompt test suite\b",
                r"\bprompt regression\b", r"\badversarial prompt tests?\b",
                r"\b(?:edge|adversarial|regression) tests?\b.*\bprompt\b",
            )),
            ("prompt_optimization", (
                r"\boptimize (?:this|the) prompt\b", r"\bshorten (?:this|the) prompt\b",
                r"\breduce (?:the )?tokens?\b", r"\bcompress (?:this|the) prompt\b",
            )),
            ("model_adaptation", (
                r"\badapt (?:this|the) prompt\b.*\bmodel\b",
                r"\bsmall local model\b", r"\bgguf model\b",
                r"\bchat template\b", r"\bquantization\b",
            )),
            ("prompt_debugging", (
                r"\bdebug (?:this|the) prompt\b", r"\bprompt (?:failed|failure)\b",
                r"\bmalformed (?:json|output)\b.*\bprompt\b",
                r"\bwhy (?:did|does) (?:this|the) prompt\b",
                r"\bdebug\b.*\bprompt\b",
                r"\bprompt\b.*\bmalformed (?:json|output)\b",
            )),
            ("prompt_injection", (
                r"\bprompt injection\b", r"\binstruction injection\b",
                r"\buntrusted (?:content|documents?)\b", r"\bdata exfiltration\b",
            )),
            ("rag", (
                r"\brag\b", r"\bretrieval[- ]augmented\b",
                r"\bretrieved (?:documents?|sources?)\b", r"\bgrounded answer\b",
                r"\bcitations?\b.*\bretriev",
            )),
            ("agent_workflow", (
                r"\bmulti[- ]agent\b", r"\bagent workflow\b",
                r"\bagent orchestration\b", r"\btool permissions?\b",
                r"\bstopping conditions?\b",
            )),
            ("release", (
                r"\brelease readiness\b", r"\bprepare (?:version|v?\d)\b",
                r"\bcreate (?:a )?release\b", r"\btag (?:the )?release\b",
                r"\bprepare\b.*\brelease\b", r"\bfor release\b",
            )),
        ]
    )

    DOMAIN_MAP: Mapping[str, str] = {
        **{name: "shared development" for name in (
            "requirements_analysis", "technical_planning", "architecture",
            "file_structure", "dependency_management", "compatibility",
            "documentation", "quality_review", "revision",
        )},
        **{name: "programming" for name in (
            "code_generation", "code_explanation", "error_analysis", "debugging",
            "code_review", "refactoring", "testing", "python", "javascript",
            "powershell", "git",
        )},
        **{name: "web development" for name in (
            "html", "css", "react", "frontend", "backend", "full_stack", "api",
            "database", "browser_debugging", "responsive_design", "accessibility",
            "web_security", "deployment",
        )},
        **{name: "prompt engineering" for name in (
            "prompt_creation", "prompt_refinement", "system_prompt",
            "task_decomposition", "persona_design", "context_building",
            "few_shot", "structured_output", "prompt_evaluation",
            "prompt_testing", "prompt_optimization", "model_adaptation",
            "prompt_debugging", "prompt_injection", "rag", "agent_workflow",
        )},
        "release": "shared development",
    }

    PRIORITY: Sequence[str] = tuple(INTENT_PATTERNS)

    def __init__(self, max_intents: int = 6, minimum_score: float = 1.0) -> None:
        self.max_intents = max(1, int(max_intents))
        self.minimum_score = max(0.0, float(minimum_score))
        self._compiled = {
            name: tuple(
                re.compile(pattern, re.IGNORECASE | re.MULTILINE)
                for pattern in patterns
            )
            for name, patterns in self.INTENT_PATTERNS.items()
        }
        self.domain_map = dict(self.DOMAIN_MAP)
        self.config_path: str | None = None

    def load_config(self, path: str | Path) -> "IntentClassifier":
        """Extend intent phrases and domain labels from a module JSON file.

        Config entries are optional. Built-in developer patterns remain the
        offline-safe fallback.
        """
        config_path = Path(path).expanduser().resolve()
        if not config_path.is_file():
            return self

        data = json.loads(config_path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("routing_config.json must contain a JSON object.")

        patterns = data.get("intent_phrases", {})
        if isinstance(patterns, dict):
            for intent, phrases in patterns.items():
                if not isinstance(phrases, list):
                    continue
                compiled = list(self._compiled.get(str(intent), ()))
                for phrase in phrases:
                    value = str(phrase or "").strip()
                    if not value:
                        continue
                    if value.startswith("regex:"):
                        pattern = value[6:].strip()
                    else:
                        pattern = r"\b" + re.escape(value).replace(r"\ ", r"\s+") + r"\b"
                    compiled.append(
                        re.compile(pattern, re.IGNORECASE | re.MULTILINE)
                    )
                self._compiled[str(intent)] = tuple(compiled)

        domains = data.get("domain_map", {})
        if isinstance(domains, dict):
            for intent, domain in domains.items():
                if str(intent).strip() and str(domain).strip():
                    self.domain_map[str(intent)] = str(domain)

        if "max_intents" in data:
            self.max_intents = max(1, int(data["max_intents"]))

        self.config_path = str(config_path)
        return self

    @staticmethod
    def _normalize(prompt: Any) -> str:
        return str(prompt or "").strip()

    def score(self, prompt: Any) -> Dict[str, float]:
        text = self._normalize(prompt)
        scores: Dict[str, float] = {}

        for intent, patterns in self._compiled.items():
            hits = 0
            coverage = 0
            for pattern in patterns:
                matches = list(pattern.finditer(text))
                if matches:
                    hits += 1
                    coverage += sum(max(1, len(match.group(0).split())) for match in matches)
            if hits:
                scores[intent] = round((hits * 3.0) + min(8.0, coverage * 0.35), 3)

        self._apply_composite_scores(text, scores)
        return scores

    @staticmethod
    def _boost(scores: Dict[str, float], intent: str, value: float) -> None:
        scores[intent] = round(scores.get(intent, 0.0) + value, 3)

    def _apply_composite_scores(self, text: str, scores: Dict[str, float]) -> None:
        lowered = text.lower()

        if "traceback" in lowered or "stack trace" in lowered:
            self._boost(scores, "error_analysis", 5.0)
            self._boost(scores, "debugging", 3.0)

        if "complete" in lowered and ("file" in lowered or "code" in lowered):
            self._boost(scores, "code_generation", 3.0)

        if "react" in lowered:
            self._boost(scores, "react", 7.0)
            self._boost(scores, "frontend", 2.0)

        if "powershell" in lowered or ".ps1" in lowered:
            self._boost(scores, "powershell", 7.0)

        if "github" in lowered or re.search(r"\bgit\s+(?:add|commit|push|pull|status|branch|remote)\b", lowered):
            self._boost(scores, "git", 7.0)

        if "prompt" in lowered:
            explicit_prompt_intents = [
                name for name in scores
                if self.domain_map.get(name) == "prompt engineering"
            ]

            if re.search(r"\b(?:test suite|edge cases?|adversarial cases?|regression tests?)\b", lowered):
                self._boost(scores, "prompt_testing", 12.0)

            if (
                "debug" in lowered
                or "malformed json" in lowered
                or "malformed output" in lowered
                or "returns malformed" in lowered
            ):
                self._boost(scores, "prompt_debugging", 14.0)

            if not explicit_prompt_intents:
                # The word "prompt" alone is context, not a prompt-engineering request.
                pass

        if "frontend" in lowered and "backend" in lowered:
            self._boost(scores, "full_stack", 7.0)

        if "api" in lowered and "database" in lowered and (
            "frontend" in lowered or "react" in lowered
        ):
            self._boost(scores, "full_stack", 5.0)

        if (
            ("security" in lowered or "secure" in lowered)
            and any(
                term in lowered
                for term in ("web", "browser", "api", "login", "session", "upload")
            )
        ):
            self._boost(scores, "web_security", 7.0)

        if re.search(r"\b(?:create|generate|write|add)\s+(?:unit |integration |regression |end[- ]to[- ]end )?tests?\b", lowered):
            self._boost(scores, "testing", 8.0)

        if "release" in lowered:
            self._boost(scores, "release", 8.0)

        if not scores and any(
            term in lowered for term in (
                "code", "program", "software", "project", "script", "developer",
                "website", "application", "repository",
            )
        ):
            self._boost(scores, "requirements_analysis", 1.5)

    def classify(self, prompt: Any) -> List[str]:
        scores = self.score(prompt)
        priority_index = {name: index for index, name in enumerate(self.PRIORITY)}
        ranked = sorted(
            scores,
            key=lambda name: (
                -scores[name],
                priority_index.get(name, len(priority_index)),
                name,
            ),
        )
        return [
            name for name in ranked
            if scores[name] >= self.minimum_score
        ][: self.max_intents]

    def extract(self, prompt: Any) -> Dict[str, Any]:
        intents = self.classify(prompt)
        scores = self.score(prompt)
        primary = intents[0] if intents else "general"
        domains: List[str] = []
        for intent in intents:
            domain = self.domain_map.get(intent)
            if domain and domain not in domains:
                domains.append(domain)

        top_score = scores.get(primary, 0.0)
        confidence = 0.0 if primary == "general" else min(1.0, top_score / 12.0)

        return {
            "primary": primary,
            "intents": intents,
            "scores": {name: scores[name] for name in intents},
            "domains": domains,
            "confidence": round(confidence, 3),
        }

    def primary(self, prompt: Any) -> str:
        return self.extract(prompt)["primary"]

    def detect(self, prompt: Any) -> List[str]:
        return self.classify(prompt)

    def diagnostics(self, prompt: Any) -> Dict[str, Any]:
        result = self.extract(prompt)
        result["text_length"] = len(self._normalize(prompt))
        return result

    def __call__(self, prompt: Any) -> Dict[str, Any]:
        return self.extract(prompt)

    def __repr__(self) -> str:
        return (
            f"<IntentClassifier intents={len(self._compiled)} "
            f"max_intents={self.max_intents}>"
        )
