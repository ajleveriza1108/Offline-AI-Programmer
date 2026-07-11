from __future__ import annotations


class CircularDependencyDetector:
    """
    ====================================================

    Circular Dependency Detector

    Detects circular references between skills.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def detect(

        self

    ):

        visited = set()

        stack = []

        cycles = []

        def dfs(

            skill

        ):

            name = skill.name.lower()

            if name in stack:

                index = stack.index(

                    name

                )

                cycles.append(

                    stack[index:] + [

                        name

                    ]

                )

                return

            if name in visited:

                return

            visited.add(

                name

            )

            stack.append(

                name

            )

            for dependency in skill.dependencies:

                target = self.registry.get(

                    dependency

                )

                if target:

                    dfs(

                        target

                    )

            stack.pop()

        for skill in self.registry:

            dfs(

                skill

            )

        return cycles

    # -----------------------------------------------------

    def passed(

        self

    ):

        return len(

            self.detect()

        ) == 0

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.detect()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<CircularDependencyDetector>"