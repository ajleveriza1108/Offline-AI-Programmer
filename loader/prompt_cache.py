from __future__ import annotations

import hashlib
import json
from pathlib import Path


class PromptCache:
    """
    ====================================================

    Prompt Cache

    Stores generated prompts to avoid rebuilding the
    same prompt repeatedly.

    ====================================================
    """

    def __init__(

        self,

        cache_directory

    ):

        self.cache_directory = Path(

            cache_directory

        )

        self.cache_directory.mkdir(

            parents=True,

            exist_ok=True

        )

    # -----------------------------------------------------

    def _key(

        self,

        prompt,

        context=""

    ):

        value = (

            prompt

            + "\n"

            + context

        )

        return hashlib.sha256(

            value.encode(

                "utf-8"

            )

        ).hexdigest()

    # -----------------------------------------------------

    def _path(

        self,

        key

    ):

        return self.cache_directory / f"{key}.json"

    # -----------------------------------------------------

    def exists(

        self,

        prompt,

        context=""

    ):

        return self._path(

            self._key(

                prompt,

                context

            )

        ).exists()

    # -----------------------------------------------------

    def load(

        self,

        prompt,

        context=""

    ):

        path = self._path(

            self._key(

                prompt,

                context

            )

        )

        if not path.exists():

            return None

        return json.loads(

            path.read_text(

                encoding="utf-8"

            )

        )

    # -----------------------------------------------------

    def save(

        self,

        prompt,

        context,

        final_prompt

    ):

        path = self._path(

            self._key(

                prompt,

                context

            )

        )

        path.write_text(

            json.dumps(

                {

                    "prompt": prompt,

                    "context": context,

                    "final_prompt": final_prompt

                },

                indent=4,

                ensure_ascii=False

            ),

            encoding="utf-8"

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        for file in self.cache_directory.glob(

            "*.json"

        ):

            file.unlink(

                missing_ok=True

            )

    # -----------------------------------------------------

    def size(

        self

    ):

        return len(

            list(

                self.cache_directory.glob(

                    "*.json"

                )

            )

        )

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return self.size()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<PromptCache entries={self.size()}>"

        )