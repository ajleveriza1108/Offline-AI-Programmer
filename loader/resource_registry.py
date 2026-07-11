from __future__ import annotations


class ResourceRegistry:
    """
    Registry of loaded resources.
    """

    def __init__(

        self

    ):

        self.resources = {}

    # -----------------------------------------------------

    def register(

        self,

        path,

        text

    ):

        self.resources[

            str(path)

        ] = text

    # -----------------------------------------------------

    def get(

        self,

        path

    ):

        return self.resources.get(

            str(path)

        )

    # -----------------------------------------------------

    def exists(

        self,

        path

    ):

        return (

            str(path)

            in self.resources

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.resources.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.resources

        )