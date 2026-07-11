from __future__ import annotations


class SkillValidator:
    """
    ====================================================

    Skill Validator

    Validates every loaded skill.

    ====================================================
    """

    REQUIRED_FIELDS = (

        "name",

        "category",

        "action",

        "priority",

        "enabled",

        "dependencies",

        "tags",

        "path"

    )

    def validate(

        self,

        registry

    ):

        report = []

        for skill in registry:

            errors = []

            for field in self.REQUIRED_FIELDS:

                if not hasattr(

                    skill,

                    field

                ):

                    errors.append(

                        f"Missing field: {field}"

                    )

            report.append(

                {

                    "skill": getattr(

                        skill,

                        "name",

                        "<unknown>"

                    ),

                    "valid": len(

                        errors

                    ) == 0,

                    "errors": errors

                }

            )

        return report

    # -----------------------------------------------------

    def passed(

        self,

        registry

    ):

        return all(

            item["valid"]

            for item in self.validate(

                registry

            )

        )

    # -----------------------------------------------------

    def __call__(

        self,

        registry

    ):

        return self.validate(

            registry

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<SkillValidator>"