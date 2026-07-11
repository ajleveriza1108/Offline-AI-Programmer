from __future__ import annotations


class ResourceBundle:
    """
    ====================================================

    Resource Bundle

    Holds ordered resources.

    ====================================================
    """

    def __init__(

        self

    ):

        self.resources = []

    # -----------------------------------------------------

    def add(

        self,

        path,

        text

    ):

        self.resources.append(

            {

                "path": path,

                "text": text

            }

        )

    # -----------------------------------------------------

    def extend(

        self,

        resources

    ):

        self.resources.extend(

            resources

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.resources.clear()

    # -----------------------------------------------------

    def texts(

        self

    ):

        return [

            item["text"]

            for item

            in self.resources

        ]

    # -----------------------------------------------------

    def paths(

        self

    ):

        return [

            item["path"]

            for item

            in self.resources

        ]

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.resources

        )

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ResourceBundle resources={len(self.resources)}>"
        )