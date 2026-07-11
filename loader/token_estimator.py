from __future__ import annotations


class TokenEstimator:
    """
    Rough token estimation.
    """

    def estimate(

        self,

        text

    ):

        return max(

            1,

            len(text) // 4

        )

    # -----------------------------------------------------

    def remaining(

        self,

        text,

        limit

    ):

        used = self.estimate(

            text

        )

        return max(

            0,

            limit - used

        )

    # -----------------------------------------------------

    def diagnostics(

        self,

        text,

        limit=32000

    ):

        used = self.estimate(

            text

        )

        return {

            "tokens": used,

            "remaining": max(

                0,

                limit - used

            ),

            "limit": limit

        }

    # -----------------------------------------------------

    def __call__(

        self,

        text

    ):

        return self.estimate(

            text

        )