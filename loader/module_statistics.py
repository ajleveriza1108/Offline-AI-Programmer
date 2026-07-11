from __future__ import annotations


class ModuleStatistics:
    """
    ====================================================

    Module Statistics

    Statistics for discovered modules.

    ====================================================
    """

    def calculate(

        self,

        registry

    ):

        enabled = 0

        disabled = 0

        priority = 0

        for module in registry.values():

            manifest = module["manifest"]

            if manifest.get(

                "enabled",

                True

            ):

                enabled += 1

            else:

                disabled += 1

            priority += manifest.get(

                "priority",

                0

            )

        total = len(

            registry

        )

        average = (

            priority / total

            if total

            else 0

        )

        return {

            "modules": total,

            "enabled": enabled,

            "disabled": disabled,

            "average_priority": average

        }

    # -----------------------------------------------------

    def __call__(

        self,

        registry

    ):

        return self.calculate(

            registry

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ModuleStatistics>"