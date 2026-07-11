from __future__ import annotations


class SkillMatcher:
    """
    ====================================================

    Skill Matcher

    Matches registry skills against detected intents.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def match(

        self,

        intents

    ):

        matched = []

        seen = set()

        for intent in intents:

            for skill in self.registry.find_by_action(

                intent

            ):

                key = skill.name.lower()

                if key in seen:

                    continue

                seen.add(

                    key

                )

                matched.append(

                    skill

                )

        return matched

    # -----------------------------------------------------

    def names(

        self,

        intents

    ):

        return [

            skill.name

            for skill in self.match(

                intents

            )

        ]

    # -----------------------------------------------------

    def __call__(

        self,

        intents

    ):

        return self.match(

            intents

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<SkillMatcher>"