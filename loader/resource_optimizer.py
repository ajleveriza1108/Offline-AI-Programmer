from __future__ import annotations


class ResourceOptimizer:
    """
    ====================================================

    Resource Optimizer

    Removes duplicate resources while preserving order.

    ====================================================
    """

    def optimize(

        self,

        resources

    ):

        optimized = []

        seen = set()

        for resource in resources:

            key = str(

                resource

            ).lower()

            if key in seen:

                continue

            seen.add(

                key

            )

            optimized.append(

                resource

            )

        return optimized

    # -----------------------------------------------------

    def diagnostics(

        self,

        original,

        optimized

    ):

        return {

            "original": len(

                original

            ),

            "optimized": len(

                optimized

            ),

            "removed":

                len(

                    original

                )

                -

                len(

                    optimized

                )

        }

    # -----------------------------------------------------

    def __call__(

        self,

        resources

    ):

        return self.optimize(

            resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceOptimizer>"