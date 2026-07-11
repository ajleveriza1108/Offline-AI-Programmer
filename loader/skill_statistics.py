from __future__ import annotations

from collections import Counter


class SkillStatistics:
    """
    ====================================================

    Skill Statistics

    Generates statistics about the loaded skills.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def summary(

        self

    ):

        categories = Counter()

        tags = Counter()

        actions = Counter()

        enabled = 0

        disabled = 0

        for skill in self.registry:

            if skill.enabled:

                enabled += 1

            else:

                disabled += 1

            categories[

                skill.category

            ] += 1

            actions[

                skill.action

            ] += 1

            for tag in skill.tags:

                tags[tag] += 1

        return {

            "skills": len(

                self.registry

            ),

            "enabled": enabled,

            "disabled": disabled,

            "categories": dict(

                categories

            ),

            "actions": dict(

                actions

            ),

            "tags": dict(

                tags

            )

        }

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.summary()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<SkillStatistics>"