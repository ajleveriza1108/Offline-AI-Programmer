from __future__ import annotations

from pathlib import Path


class SkillCache:
    """
    Skill Cache

    In-memory cache of loaded markdown files.

    """

    def __init__(

        self

    ):

        self.cache = {}

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.cache.clear()

    # -----------------------------------------------------

    def load(

        self,

        file: Path

    ):

        key = str(

            file.resolve()

        )

        if key in self.cache:

            return self.cache[key]

        try:

            text = file.read_text(

                encoding="utf-8",

                errors="ignore"

            )

        except Exception:

            return ""

        self.cache[key] = text

        return text

    # -----------------------------------------------------

    def preload(

        self,

        files

    ):

        for file in files:

            self.load(

                file

            )

    # -----------------------------------------------------

    def exists(

        self,

        file: Path

    ):

        return str(

            file.resolve()

        ) in self.cache

    # -----------------------------------------------------

    def remove(

        self,

        file: Path

    ):

        self.cache.pop(

            str(

                file.resolve()

            ),

            None

        )

    # -----------------------------------------------------

    def size(

        self

    ):

        return len(

            self.cache

        )

    # -----------------------------------------------------

    def memory_usage(

        self

    ):

        return sum(

            len(v)

            for v in self.cache.values()

        )

    # -----------------------------------------------------

    def statistics(

        self

    ):

        return {

            "entries": self.size(),

            "characters": self.memory_usage()

        }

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

            f"<SkillCache entries={self.size()}>"

        )