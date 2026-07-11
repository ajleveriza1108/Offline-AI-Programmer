from __future__ import annotations

from pathlib import Path


class ResourceIndex:
    """
    ====================================================

    Resource Index

    Fast lookup for every markdown resource.

    ====================================================
    """

    def __init__(self):

        self.resources = {}

    # -----------------------------------------------------

    def clear(self):

        self.resources.clear()

    # -----------------------------------------------------

    def add(

        self,

        path: Path

    ):

        self.resources[

            path.stem.lower()

        ] = path

    # -----------------------------------------------------

    def build(

        self,

        paths

    ):

        self.clear()

        for path in paths:

            self.add(

                Path(path)

            )

        return self

    # -----------------------------------------------------

    def get(

        self,

        name

    ):

        return self.resources.get(

            name.lower()

        )

    # -----------------------------------------------------

    def exists(

        self,

        name

    ):

        return name.lower() in self.resources

    # -----------------------------------------------------

    def names(

        self

    ):

        return sorted(

            self.resources.keys()

        )

    # -----------------------------------------------------

    def paths(

        self

    ):

        return list(

            self.resources.values()

        )

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.resources

        )

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.resources.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ResourceIndex resources={len(self.resources)}>"
        )