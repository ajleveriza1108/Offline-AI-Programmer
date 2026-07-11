from __future__ import annotations

from pathlib import Path


class Workspace:

    """
    Active workspace.
    """

    def __init__(

        self,

        root

    ):

        self.root = Path(root)

    # -----------------------------------------------------

    def resolve(

        self,

        *parts

    ):

        return self.root.joinpath(

            *parts

        )

    # -----------------------------------------------------

    def exists(

        self,

        *parts

    ):

        return self.resolve(

            *parts

        ).exists()

    # -----------------------------------------------------

    def mkdir(

        self,

        *parts

    ):

        self.resolve(

            *parts

        ).mkdir(

            parents=True,

            exist_ok=True

        )

    # -----------------------------------------------------

    def __repr__(self):

        return (

            f"<Workspace root={self.root}>"

        )