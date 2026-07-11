from __future__ import annotations

import time


class PipelineProfiler:
    """
    ====================================================

    Pipeline Profiler

    Measures every stage of the pipeline.

    ====================================================
    """

    def __init__(

        self

    ):

        self.stages = {}

    # -----------------------------------------------------

    def begin(

        self,

        stage

    ):

        self.stages[

            stage

        ] = {

            "start": time.perf_counter()

        }

    # -----------------------------------------------------

    def end(

        self,

        stage

    ):

        if stage not in self.stages:

            return

        self.stages[

            stage

        ][

            "elapsed"

        ] = (

            time.perf_counter()

            -

            self.stages[

                stage

            ][

                "start"

            ]

        )

    # -----------------------------------------------------

    def report(

        self

    ):

        return {

            key:

            round(

                value.get(

                    "elapsed",

                    0

                ),

                5

            )

            for key, value

            in self.stages.items()

        }

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.stages.clear()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<PipelineProfiler stages={len(self.stages)}>"
        )