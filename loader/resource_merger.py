from __future__ import annotations


class ResourceMerger:
    """
    ====================================================

    Resource Merger

    Merges multiple resource collections.

    ====================================================
    """

    def merge(

        self,

        *collections

    ):

        merged = []

        seen = set()

        for collection in collections:

            for resource in collection:

                key = str(

                    resource["path"]

                ).lower()

                if key in seen:

                    continue

                seen.add(

                    key

                )

                merged.append(

                    resource

                )

        return merged

    # -----------------------------------------------------

    def __call__(

        self,

        *collections

    ):

        return self.merge(

            *collections

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceMerger>"