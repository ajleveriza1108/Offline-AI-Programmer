from __future__ import annotations

from collections import defaultdict


class DependencyValidator:
    """
    ====================================================

    Dependency Validator

    Validates:

    • Missing dependencies
    • Circular dependencies
    • Duplicate dependencies
    • Self dependencies

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def validate(

        self

    ):

        return {

            "missing": self.find_missing(),

            "duplicates": self.find_duplicates(),

            "circular": self.find_circular(),

            "self_dependencies": self.find_self_dependencies()

        }

    # -----------------------------------------------------

    def find_missing(

        self

    ):

        missing = []

        for skill in self.registry:

            for dependency in skill.dependencies:

                if not self.registry.exists(

                    dependency

                ):

                    missing.append(

                        {

                            "skill": skill.name,

                            "missing": dependency

                        }

                    )

        return missing

    # -----------------------------------------------------

    def find_duplicates(

        self

    ):

        duplicates = []

        for skill in self.registry:

            seen = set()

            for dependency in skill.dependencies:

                key = dependency.lower()

                if key in seen:

                    duplicates.append(

                        {

                            "skill": skill.name,

                            "dependency": dependency

                        }

                    )

                else:

                    seen.add(

                        key

                    )

        return duplicates

    # -----------------------------------------------------

    def find_self_dependencies(

        self

    ):

        issues = []

        for skill in self.registry:

            for dependency in skill.dependencies:

                if dependency.lower() == skill.name.lower():

                    issues.append(

                        skill.name

                    )

        return issues

    # -----------------------------------------------------

    def find_circular(

        self

    ):

        graph = defaultdict(

            list

        )

        for skill in self.registry:

            graph[

                skill.name.lower()

            ] = [

                dependency.lower()

                for dependency

                in skill.dependencies

            ]

        visited = set()

        stack = set()

        cycles = []

        def dfs(

            node,

            path

        ):

            visited.add(

                node

            )

            stack.add(

                node

            )

            path.append(

                node

            )

            for neighbor in graph.get(

                node,

                []

            ):

                if neighbor not in visited:

                    dfs(

                        neighbor,

                        path

                    )

                elif neighbor in stack:

                    index = path.index(

                        neighbor

                    )

                    cycles.append(

                        path[index:] + [

                            neighbor

                        ]

                    )

            stack.remove(

                node

            )

            path.pop()

        for node in graph:

            if node not in visited:

                dfs(

                    node,

                    []

                )

        return cycles

    # -----------------------------------------------------

    def passed(

        self

    ):

        result = self.validate()

        return (

            not result["missing"]

            and

            not result["duplicates"]

            and

            not result["circular"]

            and

            not result["self_dependencies"]

        )

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.validate()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            "<DependencyValidator>"
        )