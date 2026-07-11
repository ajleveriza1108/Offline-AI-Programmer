from __future__ import annotations


class ExecutionState:
    """
    Tracks execution progress.
    """

    STAGES = [

        "intent",

        "routing",

        "dependency",

        "resources",

        "prompt",

        "quality",

        "completed"

    ]

    def __init__(

        self

    ):

        self.current = None

    # -----------------------------------------------------

    def enter(

        self,

        stage

    ):

        self.current = stage

        return stage

    # -----------------------------------------------------

    def finished(

        self

    ):

        return self.current == "completed"

    # -----------------------------------------------------

    def reset(

        self

    ):

        self.current = None

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ExecutionState stage={self.current}>"

        )