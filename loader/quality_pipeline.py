from __future__ import annotations

from threading import RLock
from typing import Any, Dict, Optional, Tuple

try:
    from .budget_manager import BudgetManager
    from .pipeline_profiler import PipelineProfiler
    from .prompt_statistics import PromptStatistics
    from .quality_manager import QualityManager
    from .token_budget_manager import TokenBudgetManager
except ImportError:
    from budget_manager import BudgetManager
    from pipeline_profiler import PipelineProfiler
    from prompt_statistics import PromptStatistics
    from quality_manager import QualityManager
    from token_budget_manager import TokenBudgetManager

try:
    from .prompt_pipeline import PromptPipeline
except ImportError:
    try:
        from prompt_pipeline import PromptPipeline
    except ImportError:
        PromptPipeline = None  # type: ignore[assignment,misc]


class QualityPipeline:
    """
    Final prompt validation and optional optimization pipeline.

    Validation is non-destructive. Optional processing protects the complete
    ``# USER REQUEST`` section by optimizing only the preceding engine context.
    If the user-request section alone exceeds the configured budget, it is
    returned intact and validation reports the budget violation.
    """

    USER_REQUEST_MARKER = "# USER REQUEST"
    DEFAULT_CHARACTER_LIMIT = 12000
    DEFAULT_TOKEN_LIMIT = 32000

    def __init__(
        self,
        limit: int = DEFAULT_CHARACTER_LIMIT,
        token_limit: int = DEFAULT_TOKEN_LIMIT,
        processor: Optional[Any] = None,
    ) -> None:
        self.limit = max(1, int(limit))
        self.token_limit = max(1, int(token_limit))

        self.quality = QualityManager()
        self.budget = BudgetManager(self.limit)
        self.tokens = TokenBudgetManager(self.token_limit)
        self.statistics = PromptStatistics()
        self.profiler = PipelineProfiler()

        if processor is not None:
            self.processor = processor
        elif PromptPipeline is not None:
            self.processor = PromptPipeline(self.limit)
        else:
            self.processor = None

        # Compatibility alias for callers that expect a nested pipeline.
        self.pipeline = self.processor

        self._lock = RLock()
        self._last_report: Dict[str, Any] = {}

    # -----------------------------------------------------

    @staticmethod
    def _text(prompt: Any) -> str:
        if prompt is None:
            return ""
        return str(prompt)

    # -----------------------------------------------------

    def _split_user_request(self, prompt: str) -> Tuple[str, str]:
        index = prompt.rfind(self.USER_REQUEST_MARKER)
        if index < 0:
            return prompt, ""
        return prompt[:index].rstrip(), prompt[index:].lstrip()

    # -----------------------------------------------------

    def _process_prefix(self, prefix: str, limit: int) -> str:
        if not prefix or limit <= 0:
            return ""

        if self.processor is None:
            return prefix[:limit].rstrip()

        processor_limit = getattr(self.processor, "budget", None)
        old_budget_limit = getattr(processor_limit, "max_characters", None)

        optimizer = getattr(self.processor, "optimizer", None)
        old_optimizer_limit = getattr(optimizer, "max_characters", None)

        try:
            if old_budget_limit is not None:
                processor_limit.max_characters = limit
            if old_optimizer_limit is not None:
                optimizer.max_characters = limit

            processed = self.processor.process(prefix)
            return self._text(processed)[:limit].rstrip()
        finally:
            if old_budget_limit is not None:
                processor_limit.max_characters = old_budget_limit
            if old_optimizer_limit is not None:
                optimizer.max_characters = old_optimizer_limit

    # -----------------------------------------------------

    def process(self, prompt: Any) -> str:
        """Optimize a prompt without truncating its user-request section."""
        with self._lock:
            text = self._text(prompt)
            prefix, request = self._split_user_request(text)

            if request:
                if len(request) >= self.limit:
                    return request

                separator = "\n\n" if prefix.strip() else ""
                prefix_limit = self.limit - len(request) - len(separator)
                processed_prefix = self._process_prefix(prefix, prefix_limit)

                if processed_prefix:
                    return f"{processed_prefix}{separator}{request}"
                return request

            return self._process_prefix(text, self.limit)

    # -----------------------------------------------------

    def optimize(self, prompt: Any) -> str:
        return self.process(prompt)

    # -----------------------------------------------------

    def _section_issues(self, prompt: str) -> list[str]:
        issues: list[str] = []

        marker_count = prompt.count(self.USER_REQUEST_MARKER)
        if marker_count > 1:
            issues.append("Duplicate USER REQUEST section.")
        elif marker_count == 1:
            _, request = self._split_user_request(prompt)
            body = request[len(self.USER_REQUEST_MARKER):].strip()
            if not body:
                issues.append("USER REQUEST section is empty.")

        if "\x00" in prompt:
            issues.append("Prompt contains null characters.")

        return issues

    # -----------------------------------------------------

    def validate(
        self,
        prompt: Any,
        process: bool = False,
    ) -> Dict[str, Any]:
        """Validate a prompt and return a backward-compatible report."""
        with self._lock:
            self.profiler.reset()
            self.profiler.begin("quality_pipeline")

            original = self._text(prompt)
            evaluated = self.process(original) if process else original

            self.profiler.begin("quality_manager")
            base = self.quality.validate(evaluated)
            self.profiler.end("quality_manager")

            issues = list(base.get("issues", []))
            issues.extend(self._section_issues(evaluated))

            character_report = self.budget.usage(evaluated)
            token_report = self.tokens.diagnostics(evaluated)

            if len(evaluated) > self.limit:
                issues.append(
                    f"Prompt exceeds character budget "
                    f"({len(evaluated)} > {self.limit})."
                )

            if not token_report["fits"]:
                issues.append(
                    f"Prompt exceeds token budget "
                    f"({token_report['used']} > {self.token_limit})."
                )

            issues = list(dict.fromkeys(issues))
            valid = not issues

            self.profiler.end("quality_pipeline")

            report: Dict[str, Any] = {
                "valid": valid,
                "issues": issues,
                "length": len(evaluated),
                "characters": character_report,
                "tokens": token_report,
                "statistics": self.statistics.calculate(evaluated),
                "processed": process,
                "changed": evaluated != original,
                "profile": self.profiler.report(),
            }

            self._last_report = report
            return dict(report)

    # -----------------------------------------------------

    def process_and_validate(self, prompt: Any) -> Dict[str, Any]:
        processed = self.process(prompt)
        report = self.validate(processed)
        report["prompt"] = processed
        report["changed"] = processed != self._text(prompt)
        report["processed"] = True
        self._last_report = dict(report)
        return report

    # -----------------------------------------------------

    def diagnostics(
        self,
        prompt: Any,
        process: bool = False,
    ) -> Dict[str, Any]:
        report = self.validate(prompt, process=process)
        return {
            "quality": {
                "valid": report["valid"],
                "issues": list(report["issues"]),
                "length": report["length"],
            },
            "budget": dict(report["characters"]),
            "tokens": dict(report["tokens"]),
            "statistics": dict(report["statistics"]),
            "processed": report["processed"],
            "changed": report["changed"],
            "profile": dict(report["profile"]),
        }

    # -----------------------------------------------------

    def passed(self, prompt: Any) -> bool:
        return bool(self.validate(prompt)["valid"])

    # -----------------------------------------------------

    def last_report(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._last_report)

    # -----------------------------------------------------

    def reset(self) -> None:
        with self._lock:
            self.profiler.reset()
            self._last_report = {}

    # -----------------------------------------------------

    def __call__(self, prompt: Any) -> Dict[str, Any]:
        return self.validate(prompt)

    # -----------------------------------------------------

    def __repr__(self) -> str:
        return (
            "<QualityPipeline "
            f"characters={self.limit} "
            f"tokens={self.token_limit}>"
        )
