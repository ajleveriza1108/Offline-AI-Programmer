from __future__ import annotations

import time


class ResourceProfiler:
    """
    ====================================================

    Resource Profiler

    Measures resource loading performance.

    ====================================================
    """

    def __init__(self):

        self.reset()

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.start_time = None

        self.end_time = None

        self.loaded = 0

    # -----------------------------------------------------

    def start(

        self

    ):

        self.start_time = time.perf_counter()

    # -----------------------------------------------------

    def stop(

        self,

        loaded

    ):

        self.loaded = loaded

        self.end_time = time.perf_counter()

    # -----------------------------------------------------

    @property

    def elapsed(

        self

    ):

        if self.start_time is None:

            return 0.0

        if self.end_time is None:

            return 0.0

        return self.end_time - self.start_time

    # -----------------------------------------------------

    def diagnostics(

        self

    ):

        return {

            "loaded_resources": self.loaded,

            "elapsed_seconds": round(

                self.elapsed,

                4

            )

        }

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ResourceProfiler loaded={self.loaded}>"

        )