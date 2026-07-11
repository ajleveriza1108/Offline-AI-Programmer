from __future__ import annotations

from pathlib import Path

from module_registry import ModuleRegistry


class ModuleManager:
    """
    ====================================================

    Module Manager

    High-level interface for module discovery.

    ====================================================
    """

    def __init__(

        self,

        skills_root

    ):

        self.skills_root = Path(

            skills_root

        )

        self.registry = ModuleRegistry()

    # -----------------------------------------------------

    def load(

        self

    ):

        self.registry.discover(

            self.skills_root

        )

        return self

    # -----------------------------------------------------

    def reload(

        self

    ):

        return self.load()

    # -----------------------------------------------------

    def module(

        self,

        module_id

    ):

        return self.registry.get(

            module_id

        )

    # -----------------------------------------------------

    def exists(

        self,

        module_id

    ):

        return self.registry.exists(

            module_id

        )

    # -----------------------------------------------------

    def enabled(

        self

    ):

        return self.registry.enabled()

    # -----------------------------------------------------

    def names(

        self

    ):

        return self.registry.names()

    # -----------------------------------------------------

    def statistics(

        self

    ):

        enabled = len(

            self.enabled()

        )

        total = len(

            self.registry

        )

        return {

            "modules": total,

            "enabled": enabled,

            "disabled": total - enabled

        }

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.registry

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ModuleManager modules={len(self.registry)}>"
        )