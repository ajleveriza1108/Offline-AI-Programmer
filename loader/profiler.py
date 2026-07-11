from __future__ import annotations

import time
from collections import OrderedDict


class Profiler:
    """
    ====================================================

    Runtime Profiler

    Measures execution times of each pipeline stage.

    ====================================================
    """

    def __init__(self):

        self.reset()

    # -----------------------------------------------------

    def reset(self):

        self.records = OrderedDict()

    # -----------------------------------------------------

    def start(

        self,

        stage

    ):

        self.records[stage] = {

            "start": time.perf_counter()

        }

    # -----------------------------------------------------

    def stop(

        self,

        stage

    ):

        if stage not in self.records:

            return

        end = time.perf_counter()

        start = self.records[stage]["start"]

        self.records[stage]["elapsed"] = end - start

    # -----------------------------------------------------

    def elapsed(

        self,

        stage

    ):

        if stage not in self.records:

            return 0.0

        return self.records[stage].get(

            "elapsed",

            0.0

        )

    # -----------------------------------------------------

    def total(

        self

    ):

        return sum(

            self.elapsed(stage)

            for stage in self.records

        )

    # -----------------------------------------------------

    def diagnostics(

        self

    ):

        return {

            "stages": {

                stage: self.elapsed(stage)

                for stage in self.records

            },

            "total": self.total()

        }

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.records

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<Profiler stages={len(self.records)}>"

        )