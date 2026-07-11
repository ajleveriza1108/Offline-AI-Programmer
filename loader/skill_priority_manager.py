from __future__ import annotations


class SkillPriorityManager:
    """
    ====================================================

    Skill Priority Manager

    Calculates the effective priority of skills.

    ====================================================
    """

    def __init__(

        self

    ):

        pass

    # -----------------------------------------------------

    def sort(

        self,

        skills

    ):

        return sorted(

            skills,

            key=lambda skill: (

                -self.priority(

                    skill

                ),

                skill.name.lower()

            )

        )

    # -----------------------------------------------------

    def priority(

        self,

        skill

    ):

        base = getattr(

            skill,

            "priority",

            0

        )

        enabled = getattr(

            skill,

            "enabled",

            True

        )

        if not enabled:

            return -999999

        return base

    # -----------------------------------------------------

    def highest(

        self,

        skills

    ):

        ordered = self.sort(

            skills

        )

        if ordered:

            return ordered[0]

        return None

    # -----------------------------------------------------

    def lowest(

        self,

        skills

    ):

        ordered = self.sort(

            skills

        )

        if ordered:

            return ordered[-1]

        return None

    # -----------------------------------------------------

    def __call__(

        self,

        skills

    ):

        return self.sort(

            skills

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<SkillPriorityManager>"