from __future__ import annotations

from skill_registry import SkillRegistry


class ResourceSelector:
    """
    ====================================================

    Resource Selector

    Selects only the resources required for the
    detected intent.

    ====================================================
    """

    def __init__(

        self,

        registry: SkillRegistry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def select(

        self,

        skills

    ):

        selected = []

        seen = set()

        for skill in skills:

            if skill.name.lower() in seen:

                continue

            seen.add(

                skill.name.lower()

            )

            selected.append(

                skill.path

            )

        return selected

    # -----------------------------------------------------

    def count(

        self,

        skills

    ):

        return len(

            self.select(

                skills

            )

        )

    # -----------------------------------------------------

    def __call__(

        self,

        skills

    ):

        return self.select(

            skills

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceSelector>"