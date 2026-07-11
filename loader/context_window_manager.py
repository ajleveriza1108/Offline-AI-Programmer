from __future__ import annotations


class ContextWindowManager:
    """
    ====================================================

    Context Window Manager

    Controls prompt size before sending it to the LLM.

    ====================================================
    """

    DEFAULT_LIMIT = 12000

    def __init__(

        self,

        limit=None

    ):

        self.limit = limit or self.DEFAULT_LIMIT

    # -----------------------------------------------------

    def fit(

        self,

        prompt

    ):

        if len(

            prompt

        ) <= self.limit:

            return prompt

        return prompt[

            :self.limit

        ]

    # -----------------------------------------------------

    def remaining(

        self,

        prompt

    ):

        return max(

            0,

            self.limit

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

            "limit": self.limit

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.fit(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ContextWindowManager limit={self.limit}>"
        )