from __future__ import annotations


class ResourceCollection:

    """
    Ordered collection of resources.
    """

    def __init__(self):

        self.items = []

    # -----------------------------------------------------

    def add(

        self,

        resource

    ):

        self.items.append(

            resource

        )

    # -----------------------------------------------------

    def extend(

        self,

        resources

    ):

        self.items.extend(

            resources

        )

    # -----------------------------------------------------

    def clear(self):

        self.items.clear()

    # -----------------------------------------------------

    def __iter__(self):

        return iter(

            self.items

        )

    # -----------------------------------------------------

    def __len__(self):

        return len(

            self.items

        )

    # -----------------------------------------------------

    def __repr__(self):

        return (

            f"<ResourceCollection resources={len(self.items)}>"
        )