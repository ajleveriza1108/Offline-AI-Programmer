from __future__ import annotations


class PromptStatistics:

    """
    Prompt statistics.
    """

    def calculate(

        self,

        prompt

    ):

        return {

            "characters": len(

                prompt

            ),

            "words": len(

                prompt.split()

            ),

            "lines": len(

                prompt.splitlines()

            ),

            "estimated_tokens":

                max(

                    1,

                    len(prompt) // 4

                )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.calculate(

            prompt

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<PromptStatistics>"