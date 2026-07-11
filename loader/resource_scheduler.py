from __future__ import annotations


class ResourceScheduler:
    """
    ====================================================

    Resource Scheduler

    Orders resources before PromptBuilder loads them.

    ====================================================
    """

    DEFAULT_ORDER = (

        "system",

        "engine",

        "intelligence",

        "knowledge",

        "templates",

        "examples",

        "personas",

        "styles",

        "workflows",

        "quality rules",

        "output formats",

        "skills",

        "evaluator"

    )

    def __init__(self):

        self.order = {

            name: index

            for index, name

            in enumerate(

                self.DEFAULT_ORDER

            )

        }

    # -----------------------------------------------------

    def sort(

        self,

        resources

    ):

        return sorted(

            resources,

            key=self._priority

        )

    # -----------------------------------------------------

    def _priority(

        self,

        resource

    ):

        parent = resource.parent.name.lower()

        return (

            self.order.get(

                parent,

                999

            ),

            resource.name.lower()

        )

    # -----------------------------------------------------

    def __call__(

        self,

        resources

    ):

        return self.sort(

            resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceScheduler>"