from __future__ import annotations

from module_registry import ModuleRegistry
from skill_registry import SkillRegistry


class RegistryManager:
    """
    ====================================================

    Registry Manager

    Central access point for all registries.

    ====================================================
    """

    def __init__(

        self

    ):

        self.modules = ModuleRegistry()

        self.skills = SkillRegistry()

    # -----------------------------------------------------

    def discover_modules(

        self,

        skills_root

    ):

        self.modules.discover(

            skills_root

        )

        return self.modules

    # -----------------------------------------------------

    def discover_skills(

        self,

        module_path

    ):

        self.skills.discover(

            module_path

        )

        return self.skills

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.modules.clear()

        self.skills.clear()

    # -----------------------------------------------------

    def statistics(

        self

    ):

        return {

            "modules": len(

                self.modules

            ),

            "skills": len(

                self.skills

            )

        }

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<RegistryManager modules={len(self.modules)} skills={len(self.skills)}>"
        )