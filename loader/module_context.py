from __future__ import annotations

from pathlib import Path


class ModuleContext:
    """
    ====================================================

    Module Context

    Stores information about the currently
    active module.

    ====================================================
    """

    def __init__(self):

        self.clear()

    # -----------------------------------------------------

    def clear(self):

        self.module = None

        self.path = None

        self.manifest = None

    # -----------------------------------------------------

    def load(

        self,

        module

    ):

        self.module = module

        self.path = Path(

            module["path"]

        )

        self.manifest = module["manifest"]

    # -----------------------------------------------------

    def loaded(

        self

    ):

        return self.module is not None

    # -----------------------------------------------------

    def id(

        self

    ):

        if self.manifest is None:

            return None

        return self.manifest.get(

            "id"

        )

    # -----------------------------------------------------

    def name(

        self

    ):

        if self.manifest is None:

            return None

        return self.manifest.get(

            "name"

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ModuleContext module={self.id()}>"

        )