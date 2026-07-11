from __future__ import annotations

import statistics
import time


class RuntimeBenchmark:
    """
    ====================================================

    Runtime Benchmark

    Measures runtime performance.

    ====================================================
    """

    def __init__(

        self,

        runtime

    ):

        self.runtime = runtime

    # -----------------------------------------------------

    def benchmark(

        self,

        prompt,

        runs=5

    ):

        times = []

        for _ in range(

            runs

        ):

            start = time.perf_counter()

            self.runtime.execute(

                prompt

            )

            end = time.perf_counter()

            times.append(

                end - start

            )

        return {

            "runs": runs,

            "min": min(

                times

            ),

            "max": max(

                times

            ),

            "average": statistics.mean(

                times

            ),

            "median": statistics.median(

                times

            )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt,

        runs=5

    ):

        return self.benchmark(

            prompt,

            runs

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<RuntimeBenchmark>"