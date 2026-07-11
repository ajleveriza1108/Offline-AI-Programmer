from __future__ import annotations


class EngineStatistics:

    """
    Engine statistics.
    """

    def report(

        self,

        runtime,

        registry

    ):

        return {

            "ready":

                runtime.ready,

            "skills":

                len(

                    registry

                ),

            "categories":

                len(

                    registry.by_category

                ),

            "actions":

                len(

                    registry.by_action

                ),

            "tags":

                len(

                    registry.by_tag

                )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        runtime,

        registry

    ):

        return self.report(

            runtime,

            registry

        )

    # -----------------------------------------------------

    def __repr__(self):

        return "<EngineStatistics>"