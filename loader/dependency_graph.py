from __future__ import annotations


class DependencyGraph:
    """
    ====================================================

    Dependency Graph

    Builds a dependency graph for all skills.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

        self.graph = {}

    # -----------------------------------------------------

    def build(

        self

    ):

        self.graph.clear()

        for skill in self.registry:

            self.graph[

                skill.name.lower()

            ] = [

                dependency.lower()

                for dependency

                in skill.dependencies

            ]

        return self.graph

    # -----------------------------------------------------

    def dependencies(

        self,

        skill

    ):

        return self.graph.get(

            skill.lower(),

            []

        )

    # -----------------------------------------------------

    def dependents(

        self,

        skill

    ):

        skill = skill.lower()

        output = []

        for name, deps in self.graph.items():

            if skill in deps:

                output.append(

                    name

                )

        return output

    # -----------------------------------------------------

    def exists(

        self,

        skill

    ):

        return skill.lower() in self.graph

    # -----------------------------------------------------

    def diagnostics(

        self

    ):

        return {

            "skills": len(

                self.graph

            ),

            "relationships": sum(

                len(v)

                for v in self.graph.values()

            )

        }

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.graph.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.graph

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<DependencyGraph skills={len(self.graph)}>"
        )