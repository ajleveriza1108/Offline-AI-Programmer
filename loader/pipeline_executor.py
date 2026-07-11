from __future__ import annotations

from resource_manager import ResourceManager
from prompt_builder import PromptBuilder
from runtime_optimizer import RuntimeOptimizer


class PipelineExecutor:
    """
    ====================================================

    Pipeline Executor

    Executes the final resource pipeline.

    ====================================================
    """

    def __init__(

        self

    ):

        self.resources = ResourceManager()

        self.builder = PromptBuilder()

        self.optimizer = RuntimeOptimizer()

    # -----------------------------------------------------

    def execute(

        self,

        files,

        user_prompt

    ):

        self.builder.clear()

        loaded = self.resources.load(

            files

        )

        for resource in loaded:

            self.builder.add_text(

                resource["path"].stem,

                resource["text"]

            )

        prompt = self.builder.build(

            user_prompt

        )

        return self.optimizer.optimize(

            prompt

        )

    # -----------------------------------------------------

    def __call__(

        self,

        files,

        user_prompt

    ):

        return self.execute(

            files,

            user_prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<PipelineExecutor>"