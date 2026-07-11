from __future__ import annotations

from collections import Counter


class ResourceStatistics:
    """
    ====================================================

    Resource Statistics

    Statistics for loaded resources.

    ====================================================
    """

    def calculate(

        self,

        resources

    ):

        folders = Counter()

        characters = 0

        for resource in resources:

            folders[

                resource["path"].parent.name

            ] += 1

            characters += len(

                resource["text"]

            )

        return {

            "resources": len(

                resources

            ),

            "folders": dict(

                folders

            ),

            "characters": characters

        }

    # -----------------------------------------------------

    def __call__(

        self,

        resources

    ):

        return self.calculate(

            resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceStatistics>"