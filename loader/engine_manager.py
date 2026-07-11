from __future__ import annotations

from registry_manager import RegistryManager
from resource_manager import ResourceManager
from execution_planner import ExecutionPlanner
from prompt_pipeline import PromptPipeline


class EngineManager:
    """
    ====================================================

    Engine Manager

    Coordinates the complete skill engine.

    ====================================================
    """

    def __init__(

        self

    ):

        self.registry = RegistryManager()

        self.resources = ResourceManager()

        self.pipeline = PromptPipeline()

    # -----------------------------------------------------

    def load_module(

        self,

        module_path

    ):

        skills = self.registry.discover_skills(

            module_path

        )

        planner = ExecutionPlanner(

            skills

        )

        return planner

    # -----------------------------------------------------

    def optimize(

        self,

        prompt

    ):

        return self.pipeline.process(

            prompt

        )

    # -----------------------------------------------------

    def diagnostics(

        self

    ):

        return self.registry.statistics()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<EngineManager>"