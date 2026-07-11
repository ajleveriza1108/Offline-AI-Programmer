from __future__ import annotations


class SkillIndex:
    """
    ====================================================

    Skill Index

    Fast lookup table for skills.

    ====================================================
    """

    def __init__(

        self

    ):

        self.by_name = {}

        self.by_category = {}

        self.by_tag = {}

    # -----------------------------------------------------

    def build(

        self,

        registry

    ):

        self.by_name.clear()

        self.by_category.clear()

        self.by_tag.clear()

        for skill in registry:

            self.by_name[

                skill.name.lower()

            ] = skill

            self.by_category.setdefault(

                skill.category.lower(),

                []

            ).append(

                skill

            )

            for tag in skill.tags:

                self.by_tag.setdefault(

                    tag.lower(),

                    []

                ).append(

                    skill

                )

        return self

    # -----------------------------------------------------

    def get(

        self,

        name

    ):

        return self.by_name.get(

            name.lower()

        )

    # -----------------------------------------------------

    def category(

        self,

        category

    ):

        return self.by_category.get(

            category.lower(),

            []

        )

    # -----------------------------------------------------

    def tag(

        self,

        tag

    ):

        return self.by_tag.get(

            tag.lower(),

            []

        )

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.by_name

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<SkillIndex skills={len(self.by_name)}>"
        )