from __future__ import annotations

from pathlib import Path


class ContextLoader:
    """
    ====================================================

    Context Loader

    Loads context files that can be injected into the
    final prompt.

    Supports:

    - .md
    - .txt

    ====================================================
    """

    def __init__(

        self,

        context_directory

    ):

        self.context_directory = Path(

            context_directory

        )

        self.contexts = {}

    # -----------------------------------------------------

    def load(

        self

    ):

        self.contexts.clear()

        if not self.context_directory.exists():

            return self.contexts

        self._load(

            "*.md"

        )

        self._load(

            "*.txt"

        )

        return self.contexts

    # -----------------------------------------------------

    def _load(

        self,

        pattern

    ):

        for file in self.context_directory.rglob(

            pattern

        ):

            self.contexts[

                file.stem.lower()

            ] = file.read_text(

                encoding="utf-8",

                errors="ignore"

            )

    # -----------------------------------------------------

    def exists(

        self,

        name

    ):

        return name.lower() in self.contexts

    # -----------------------------------------------------

    def get(

        self,

        name,

        default=""

    ):

        return self.contexts.get(

            name.lower(),

            default

        )

    # -----------------------------------------------------

    def names(

        self

    ):

        return sorted(

            self.contexts.keys()

        )

    # -----------------------------------------------------

    def all(

        self

    ):

        return self.contexts

    # -----------------------------------------------------

    def merge(

        self,

        *names

    ):

        blocks = []

        for name in names:

            if self.exists(

                name

            ):

                blocks.append(

                    self.get(

                        name

                    )

                )

        return "\n\n".join(

            blocks

        )

    # -----------------------------------------------------

    def reload(

        self

    ):

        return self.load()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.contexts

        )

    # -----------------------------------------------------

    def __contains__(

        self,

        item

    ):

        return self.exists(

            item

        )

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.contexts.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ContextLoader contexts={len(self.contexts)}>"
        )