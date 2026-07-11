from __future__ import annotations


class ModuleIndex:
    """
    Fast module lookup.
    """

    def __init__(

        self

    ):

        self.index = {}

    # -----------------------------------------------------

    def add(

        self,

        module_id,

        module

    ):

        self.index[

            module_id.lower()

        ] = module

    # -----------------------------------------------------

    def get(

        self,

        module_id

    ):

        return self.index.get(

            module_id.lower()

        )

    # -----------------------------------------------------

    def exists(

        self,

        module_id

    ):

        return (

            module_id.lower()

            in self.index

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.index.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.index

        )