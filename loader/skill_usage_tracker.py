from __future__ import annotations

from collections import Counter


class SkillUsageTracker:
    """
    ====================================================

    Skill Usage Tracker

    Tracks how often skills are used.

    ====================================================
    """

    def __init__(

        self

    ):

        self.counter = Counter()

    # -----------------------------------------------------

    def record(

        self,

        skills

    ):

        for skill in skills:

            self.counter[

                skill.name

            ] += 1

    # -----------------------------------------------------

    def count(

        self,

        skill_name

    ):

        return self.counter.get(

            skill_name,

            0

        )

    # -----------------------------------------------------

    def most_used(

        self,

        limit=10

    ):

        return self.counter.most_common(

            limit

        )

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.counter.clear()

    # -----------------------------------------------------

    def export(

        self

    ):

        return dict(

            self.counter

        )

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.counter

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<SkillUsageTracker skills={len(self.counter)}>"
        )