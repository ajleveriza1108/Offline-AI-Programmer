from __future__ import annotations


class QualityManager:
    """
    ====================================================

    Quality Manager

    Final validation before sending the prompt
    to the LLM.

    ====================================================
    """

    DEFAULT_CHECKS = (

        "duplicates",

        "empty",

        "length"

    )

    def __init__(

        self

    ):

        self.checks = list(

            self.DEFAULT_CHECKS

        )

    # -----------------------------------------------------

    def validate(

        self,

        prompt

    ):

        issues = []

        if not prompt.strip():

            issues.append(

                "Prompt is empty."

            )

        if len(prompt) < 50:

            issues.append(

                "Prompt is unusually short."

            )

        if prompt.count(

            "# SYSTEM"

        ) > 1:

            issues.append(

                "Duplicate SYSTEM section."

            )

        return {

            "valid": len(

                issues

            ) == 0,

            "issues": issues,

            "length": len(

                prompt

            )

        }

    # -----------------------------------------------------

    def passed(

        self,

        prompt

    ):

        return self.validate(

            prompt

        )["valid"]

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.validate(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<QualityManager>"