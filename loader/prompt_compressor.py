from __future__ import annotations

import re


class PromptCompressor:
    """
    Compresses prompts without changing meaning.
    """

    def compress(

        self,

        text

    ):

        text = re.sub(

            r"[ \t]+",

            " ",

            text

        )

        text = re.sub(

            r"\n{3,}",

            "\n\n",

            text

        )

        return text.strip()

    # -----------------------------------------------------

    def ratio(

        self,

        original,

        compressed

    ):

        if not original:

            return 0.0

        return round(

            (1 - len(compressed) / len(original)) * 100,

            2

        )

    # -----------------------------------------------------

    def diagnostics(

        self,

        original,

        compressed

    ):

        return {

            "original": len(original),

            "compressed": len(compressed),

            "saved": len(original) - len(compressed),

            "ratio": self.ratio(

                original,

                compressed

            )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        text

    ):

        return self.compress(

            text

        )