from __future__ import annotations

from token_estimator import TokenEstimator


class TokenBudgetManager:
    """
    ====================================================

    Token Budget Manager

    Keeps prompts inside the model token limit.

    ====================================================
    """

    DEFAULT_LIMIT = 32000

    def __init__(

        self,

        limit=None

    ):

        self.limit = limit or self.DEFAULT_LIMIT

        self.estimator = TokenEstimator()

    # -----------------------------------------------------

    def fits(

        self,

        prompt

    ):

        return (

            self.estimator.estimate(

                prompt

            )

            <=

            self.limit

        )

    # -----------------------------------------------------

    def remaining(

        self,

        prompt

    ):

        return self.estimator.remaining(

            prompt,

            self.limit

        )

    # -----------------------------------------------------

    def diagnostics(

        self,

        prompt

    ):

        return {

            "limit": self.limit,

            "used": self.estimator.estimate(

                prompt

            ),

            "remaining": self.remaining(

                prompt

            ),

            "fits": self.fits(

                prompt

            )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.diagnostics(

            prompt

        )