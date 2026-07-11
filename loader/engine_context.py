from __future__ import annotations


class EngineContext:
    """
    Shared engine context.
    """

    def __init__(

        self

    ):

        self.reset()

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.runtime = None

        self.registry = None

        self.module = None

        self.session = None

    # -----------------------------------------------------

    def ready(

        self

    ):

        return (

            self.runtime is not None

            and

            self.registry is not None

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<EngineContext ready={self.ready()}>"

        )