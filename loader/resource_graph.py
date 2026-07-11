from __future__ import annotations

from collections import defaultdict


class ResourceGraph:
    """
    ====================================================

    Resource Graph

    Maps resources to dependent skills.

    ====================================================
    """

    def __init__(

        self

    ):

        self.graph = defaultdict(

            list

        )

    # -----------------------------------------------------

    def add(

        self,

        resource,

        skill

    ):

        self.graph[

            resource

        ].append(

            skill

        )

    # -----------------------------------------------------

    def build(

        self,

        registry

    ):

        self.graph.clear()

        for skill in registry:

            self.add(

                str(skill.path),

                skill.name

            )

        return self.graph

    # -----------------------------------------------------

    def skills(

        self,

        resource

    ):

        return self.graph.get(

            resource,

            []

        )

    # -----------------------------------------------------

    def resources(

        self

    ):

        return list(

            self.graph.keys()

        )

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

            f"<ResourceGraph resources={len(self.graph)}>"
        )