from __future__ import annotations

from pathlib import Path

from skill_cache import SkillCache


class ResourceLoader:
    """
    ====================================================

    Resource Loader

    Loads markdown resources through SkillCache.

    ====================================================
    """

    def __init__(

        self

    ):

        self.cache = SkillCache()

    # -----------------------------------------------------

    def load(

        self,

        files

    ):

        resources = []

        for file in files:

            text = self.cache.load(

                Path(file)

            )

            if text:

                resources.append(

                    {

                        "path": Path(file),

                        "text": text

                    }

                )

        return resources

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.cache.clear()

    # -----------------------------------------------------

    def statistics(

        self

    ):

        return self.cache.statistics()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ResourceLoader cached={len(self.cache)}>"
        )