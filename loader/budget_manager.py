from __future__ import annotations


class BudgetManager:
    """
    ====================================================

    Budget Manager

    Controls the prompt size budget before
    sending to the LLM.

    ====================================================
    """

    def __init__(

        self,

        max_characters=12000

    ):

        self.max_characters = max_characters

    # -----------------------------------------------------

    def fits(

        self,

        prompt

    ):

        return len(

            prompt

        ) <= self.max_characters

    # -----------------------------------------------------

    def trim(

        self,

        prompt

    ):

        if self.fits(

            prompt

        ):

            return prompt

        return prompt[

            :self.max_characters

        ]

    # -----------------------------------------------------

    def remaining(

        self,

        prompt

    ):

        return max(

            0,

            self.max_characters

            -

            len(

                prompt

            )

        )

    # -----------------------------------------------------

    def usage(

        self,

        prompt

    ):

        return {

            "used": len(

                prompt

            ),

            "remaining": self.remaining(

                prompt

            ),

            "limit": self.max_characters,

            "percent":

                round(

                    len(prompt)

                    /

                    self.max_characters

                    *

                    100,

                    2

                )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.trim(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<BudgetManager limit={self.max_characters}>"

        )