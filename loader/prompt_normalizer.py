from __future__ import annotations

import re


class PromptNormalizer:
    """
    Normalizes the final prompt.
    """

    def normalize(

        self,

        prompt

    ):

        prompt = prompt.replace(

            "\r\n",

            "\n"

        )

        prompt = re.sub(

            r"[ \t]+",

            " ",

            prompt

        )

        prompt = re.sub(

            r"\n{3,}",

            "\n\n",

            prompt

        )

        return prompt.strip()

    # -----------------------------------------------------

    def __call__(

        self,

        prompt

    ):

        return self.normalize(

            prompt

        )