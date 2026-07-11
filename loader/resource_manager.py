from __future__ import annotations

from resource_loader import ResourceLoader
from resource_index import ResourceIndex


class ResourceManager:
    """
    ====================================================

    Resource Manager

    Coordinates loading and indexing of resources.

    ====================================================
    """

    def __init__(self):

        self.loader = ResourceLoader()

        self.index = ResourceIndex()

    # -----------------------------------------------------

    def load(

        self,

        files

    ):

        resources = self.loader.load(

            files

        )

        self.index.build(

            [

                resource["path"]

                for resource in resources

            ]

        )

        return resources

    # -----------------------------------------------------

    def get(

        self,

        name

    ):

        path = self.index.get(

            name

        )

        if path is None:

            return None

        return self.loader.cache.load(

            path

        )

    # -----------------------------------------------------

    def exists(

        self,

        name

    ):

        return self.index.exists(

            name

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.loader.clear()

        self.index.clear()

    # -----------------------------------------------------

    def statistics(

        self

    ):

        stats = self.loader.statistics()

        stats["indexed"] = len(

            self.index

        )

        return stats

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ResourceManager indexed={len(self.index)}>"
        )