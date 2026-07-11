from __future__ import annotations

import hashlib


class PipelineCache:
    """
    ====================================================

    Pipeline Cache

    Caches final prompts in memory.

    ====================================================
    """

    def __init__(

        self

    ):

        self.cache = {}

    # -----------------------------------------------------

    def _key(

        self,

        prompt,

        module

    ):

        value = (

            module

            +

            "::"

            +

            prompt

        )

        return hashlib.sha256(

            value.encode(

                "utf-8"

            )

        ).hexdigest()

    # -----------------------------------------------------

    def get(

        self,

        prompt,

        module

    ):

        return self.cache.get(

            self._key(

                prompt,

                module

            )

        )

    # -----------------------------------------------------

    def put(

        self,

        prompt,

        module,

        final_prompt

    ):

        self.cache[

            self._key(

                prompt,

                module

            )

        ] = final_prompt

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.cache.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.cache

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<PipelineCache entries={len(self.cache)}>"
        )