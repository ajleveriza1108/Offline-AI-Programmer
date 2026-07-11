from __future__ import annotations

from budget_manager import BudgetManager
from context_optimizer import ContextOptimizer
from prompt_optimizer import PromptOptimizer
from quality_manager import QualityManager


class PromptPipeline:
    """
    ====================================================

    Prompt Pipeline

    Final processing pipeline before the LLM.

    ====================================================
    """

    def __init__(

        self,

        limit=12000

    ):

        self.context = ContextOptimizer()

        self.optimizer = PromptOptimizer(

            limit

        )

        self.budget = BudgetManager(

            limit

        )

        self.quality = QualityManager()

    # -----------------------------------------------------

    def process(

        self,

        prompt

    ):

        prompt = self.context.optimize(

            prompt

        )

        prompt = self.optimizer.optimize(

            prompt

        )

        prompt = self.budget.trim(

            prompt

        )

        return prompt

    # -----------------------------------------------------

    def validate(

        self,

        prompt

    ):

        prompt = self.process(

            prompt

        )

        return self.quality.validate(

            prompt

        )

    # -----------------------------------------------------

    def diagnostics(

        self,

        prompt

    ):

        optimized = self.process(

            prompt

        )

        return {

            "quality":

                self.quality.validate(

                    optimized

                ),

            "budget":

                self.budget.usage(

                    optimized

                )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.process(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<PromptPipeline>"