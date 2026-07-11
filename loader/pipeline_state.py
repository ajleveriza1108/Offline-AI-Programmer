from __future__ import annotations


class PipelineState:

    """
    Pipeline execution state.
    """

    def __init__(self):

        self.reset()

    # -----------------------------------------------------

    def reset(self):

        self.intent_complete = False

        self.routing_complete = False

        self.dependencies_complete = False

        self.resources_complete = False

        self.prompt_complete = False

        self.quality_complete = False

    # -----------------------------------------------------

    def completed(self):

        return (

            self.intent_complete

            and

            self.routing_complete

            and

            self.dependencies_complete

            and

            self.resources_complete

            and

            self.prompt_complete

            and

            self.quality_complete

        )

    # -----------------------------------------------------

    def __repr__(self):

        return (

            f"<PipelineState complete={self.completed()}>"

        )