from __future__ import annotations

from pathlib import Path

from module_registry import ModuleRegistry
from skill_registry import SkillRegistry
from skill_cache import SkillCache
from dependency_graph import DependencyGraph


class BootstrapManager:
    """
    ====================================================

    Bootstrap Manager

    Initializes the entire AI engine.

    ====================================================
    """

    def __init__(

        self,

        skills_root

    ):

        self.skills_root = Path(

            skills_root

        )

        self.modules = ModuleRegistry()

        self.skills = SkillRegistry()

        self.cache = SkillCache()

        self.graph = None

    # -----------------------------------------------------

    def initialize(

        self

    ):

        self.modules.discover(

            self.skills_root

        )

        for module in self.modules.enabled().values():

            self.skills.discover(

                module["path"]

            )

        self.graph = DependencyGraph(

            self.skills

        )

        self.graph.build()

        self.cache.preload(

            self.skills.paths()

        )

        return self

    # -----------------------------------------------------

    def diagnostics(

        self

    ):

        return {

            "modules": len(

                self.modules

            ),

            "skills": len(

                self.skills

            ),

            "cached": len(

                self.cache

            ),

            "dependencies":

                len(

                    self.graph

                )

                if self.graph

                else 0

        }

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<BootstrapManager modules={len(self.modules)} skills={len(self.skills)}>"
        )