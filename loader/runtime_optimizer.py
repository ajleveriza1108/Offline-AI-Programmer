from __future__ import annotations

from context_optimizer import ContextOptimizer
from prompt_optimizer import PromptOptimizer
from context_window_manager import ContextWindowManager


class RuntimeOptimizer:
    """
    ====================================================

    Runtime Optimizer

    Final optimization stage before the prompt
    is sent to the LLM.

    ====================================================
    """

    def __init__(

        self,

        limit=12000

    ):

        self.context = ContextOptimizer()

        self.prompt = PromptOptimizer(

            limit

        )

        self.window = ContextWindowManager(

            limit

        )

    # -----------------------------------------------------

    def optimize(

        self,

        prompt

    ):

        prompt = self.context.optimize(

            prompt

        )

        prompt = self.prompt.optimize(

            prompt

        )

        prompt = self.window.fit(

            prompt

        )

        return prompt

    # -----------------------------------------------------

    def diagnostics(

        self,

        prompt

    ):

        optimized = self.optimize(

            prompt

        )

        return {

            "original": len(

                prompt

            ),

            "optimized": len(

                optimized

            ),

            "saved": len(

                prompt

            )

            -

            len(

                optimized

            )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.optimize(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            "<RuntimeOptimizer>"

        )