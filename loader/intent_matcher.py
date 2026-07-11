from __future__ import annotations


class IntentMatcher:
    """
    ====================================================

    Intent Matcher

    Maps classified intents to candidate skills.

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

        skills = []

        seen = set()

        for intent in intents:

            intent = intent.lower()

            for skill in self.registry.find_by_action(

                intent

            ):

                key = skill.name.lower()

                if key in seen:

                    continue

                seen.add(

                    key

                )

                skills.append(

                    skill

                )

            for skill in self.registry.find_by_tag(

                intent

            ):

                key = skill.name.lower()

                if key in seen:

                    continue

                seen.add(

                    key

                )

                skills.append(

                    skill

                )

        return skills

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

        return "<IntentMatcher>"