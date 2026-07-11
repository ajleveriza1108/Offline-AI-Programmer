from __future__ import annotations


class ResourceFilter:
    """
    ====================================================

    Resource Filter

    Filters disabled or invalid resources.

    ====================================================
    """

    def filter(

        self,

        resources

    ):

        output = []

        for resource in resources:

            text = resource.get(

                "text",

                ""

            )

            if not text.strip():

                continue

            output.append(

                resource

            )

        return output

    # -----------------------------------------------------

    def __call__(

        self,

        resources

    ):

        return self.filter(

            resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceFilter>"