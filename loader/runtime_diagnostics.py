from __future__ import annotations


class RuntimeDiagnostics:
    """
    ====================================================

    Runtime Diagnostics

    Collects diagnostics from the runtime.

    ====================================================
    """

    def __init__(

        self,

        runtime

    ):

        self.runtime = runtime

    # -----------------------------------------------------

    def collect(

        self

    ):

        data = {}

        if hasattr(

            self.runtime,

            "statistics"

        ):

            data.update(

                self.runtime.statistics()

            )

        data["ready"] = getattr(

            self.runtime,

            "ready",

            False

        )

        return data

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.collect()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<RuntimeDiagnostics>"