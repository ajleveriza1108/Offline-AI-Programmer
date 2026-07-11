from __future__ import annotations


class ModuleCache:
    """
    ====================================================

    Module Cache

    Stores loaded modules in memory.

    ====================================================
    """

    def __init__(

        self

    ):

        self.cache = {}

    # -----------------------------------------------------

    def add(

        self,

        module_id,

        module

    ):

        self.cache[

            module_id

        ] = module

    # -----------------------------------------------------

    def get(

        self,

        module_id

    ):

        return self.cache.get(

            module_id

        )

    # -----------------------------------------------------

    def exists(

        self,

        module_id

    ):

        return module_id in self.cache

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.cache.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.cache

        )

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.cache.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ModuleCache modules={len(self.cache)}>"
        )