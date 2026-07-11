from __future__ import annotations

from execution_planner import ExecutionPlanner
from resource_selector import ResourceSelector
from resource_optimizer import ResourceOptimizer
from resource_scheduler import ResourceScheduler


class Orchestrator:
    """
    ====================================================

    Orchestrator

    Coordinates planning and resource selection.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

        self.planner = ExecutionPlanner(

            registry

        )

        self.selector = ResourceSelector(

            registry

        )

        self.optimizer = ResourceOptimizer()

        self.scheduler = ResourceScheduler()

    # -----------------------------------------------------

    def execute(

        self,

        skills

    ):

        skills = self.planner.plan(

            skills

        )

        resources = self.selector.select(

            skills

        )

        resources = self.optimizer.optimize(

            resources

        )

        resources = self.scheduler.sort(

            resources

        )

        return resources

    # -----------------------------------------------------

    def __call__(

        self,

        skills

    ):

        return self.execute(

            skills

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<Orchestrator>"