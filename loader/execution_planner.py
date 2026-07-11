from __future__ import annotations

from skill_dependency import SkillDependency
from skill_conflict_resolver import SkillConflictResolver
from skill_priority_manager import SkillPriorityManager


class ExecutionPlanner:
    """
    ====================================================

    Execution Planner

    Determines the final execution order of skills.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

        self.dependency = SkillDependency(

            registry

        )

        self.priority = SkillPriorityManager()

        self.conflicts = SkillConflictResolver()

    # -----------------------------------------------------

    def plan(

        self,

        skills

    ):

        skills = self.dependency.resolve_all(

            skills

        )

        skills = self.conflicts.resolve(

            skills

        )

        skills = self.priority.sort(

            skills

        )

        return skills

    # -----------------------------------------------------

    def names(

        self,

        skills

    ):

        return [

            skill.name

            for skill in self.plan(

                skills

            )

        ]

    # -----------------------------------------------------

    def diagnostics(

        self,

        skills

    ):

        ordered = self.plan(

            skills

        )

        return {

            "count": len(

                ordered

            ),

            "order": [

                {

                    "name": skill.name,

                    "priority": skill.priority

                }

                for skill in ordered

            ]

        }

    # -----------------------------------------------------

    def __call__(

        self,

        skills

    ):

        return self.plan(

            skills

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            "<ExecutionPlanner>"

        )