from __future__ import annotations


class SkillMetrics:
    """
    ====================================================

    Skill Metrics

    Calculates statistics for the skill registry.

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

        enabled = 0

        disabled = 0

        dependencies = 0

        categories = set()

        for skill in self.registry:

            if skill.enabled:

                enabled += 1

            else:

                disabled += 1

            dependencies += len(

                skill.dependencies

            )

            categories.add(

                skill.category

            )

        return {

            "skills": len(

                self.registry

            ),

            "enabled": enabled,

            "disabled": disabled,

            "categories": len(

                categories

            ),

            "dependencies": dependencies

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

        return "<SkillMetrics>"