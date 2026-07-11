from __future__ import annotations


class PromptBudget:

    DEFAULT_LIMIT = 12000

    def __init__(

        self,

        limit=None

    ):

        self.limit = limit or self.DEFAULT_LIMIT

    # -----------------------------------------------------

    def remaining(

        self,

        prompt

    ):

        return max(

            0,

            self.limit - len(prompt)

        )

    # -----------------------------------------------------

    def percent(

        self,

        prompt

    ):

        return round(

            len(prompt) /

            self.limit * 100,

            2

        )

    # -----------------------------------------------------

    def exceeded(

        self,

        prompt

    ):

        return len(prompt) > self.limit

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return {

            "remaining": self.remaining(

                prompt

            ),

            "percent": self.percent(

                prompt

            ),

            "exceeded": self.exceeded(

                prompt

            )

        }