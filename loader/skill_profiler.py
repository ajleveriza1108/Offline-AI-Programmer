from __future__ import annotations

import time


class SkillProfiler:
    """
    ====================================================

    Skill Profiler

    Measures execution time of the skill pipeline.

    ====================================================
    """

    def __init__(

        self

    ):

        self.records = {}

    # -----------------------------------------------------

    def start(

        self,

        name

    ):

        self.records[name] = {

            "start": time.perf_counter()

        }

    # -----------------------------------------------------

    def stop(

        self,

        name

    ):

        if name not in self.records:

            return

        end = time.perf_counter()

        start = self.records[name]["start"]

        self.records[name]["elapsed"] = end - start

    # -----------------------------------------------------

    def elapsed(

        self,

        name

    ):

        if name not in self.records:

            return 0.0

        return self.records[name].get(

            "elapsed",

            0.0

        )

    # -----------------------------------------------------

    def summary(

        self

    ):

        return {

            key: value.get(

                "elapsed",

                0.0

            )

            for key, value

            in self.records.items()

        }

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.records.clear()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<SkillProfiler records={len(self.records)}>"
        )