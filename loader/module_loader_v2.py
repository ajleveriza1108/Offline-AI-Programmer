from __future__ import annotations

from pathlib import Path

from module_registry import ModuleRegistry
from module_validator import ModuleValidator
from module_cache import ModuleCache


class ModuleLoaderV2:
    """
    ====================================================

    Module Loader V2

    Discovers, validates and caches modules.

    ====================================================
    """

    def __init__(self):

        self.registry = ModuleRegistry()

        self.validator = ModuleValidator()

        self.cache = ModuleCache()

    # -----------------------------------------------------

    def discover(

        self,

        skills_root

    ):

        modules = self.registry.discover(

            skills_root

        )

        for module_id, module in modules.items():

            report = self.validator.validate(

                module["path"]

            )

            if report["valid"]:

                self.cache.add(

                    module_id,

                    module

                )

        return self.cache

    # -----------------------------------------------------

    def module(

        self,

        module_id

    ):

        return self.cache.get(

            module_id

        )

    # -----------------------------------------------------

    def modules(

        self

    ):

        return list(

            self.cache

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ModuleLoaderV2 modules={len(self.cache)}>"
        )