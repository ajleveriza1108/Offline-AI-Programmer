from __future__ import annotations


class PipelineOrchestrator:
    """
    ====================================================

    Pipeline Orchestrator

    Final orchestration pipeline.

    ====================================================
    """

    def __init__(

        self,

        runtime

    ):

        self.runtime = runtime

    # -----------------------------------------------------

    def execute(

        self,

        prompt,

        context=""

    ):

        return self.runtime.execute(

            prompt,

            context

        )

    # -----------------------------------------------------

    def classify(

        self,

        prompt

    ):

        return self.runtime.classify(

            prompt

        )

    # -----------------------------------------------------

    def route(

        self,

        prompt

    ):

        return self.runtime.route(

            prompt

        )

    # -----------------------------------------------------

    def build(

        self,

        prompt,

        context=""

    ):

        return self.runtime.build(

            prompt,

            context

        )

    # -----------------------------------------------------

    def diagnostics(

        self,

        prompt,

        context=""

    ):

        return self.runtime.diagnostics(

            prompt,

            context

        )

    # -----------------------------------------------------

    def __call__(

        self,

        prompt,

        context=""

    ):

        return self.execute(

            prompt,

            context

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<PipelineOrchestrator>"