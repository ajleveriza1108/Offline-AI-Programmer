from __future__ import annotations


class ExecutionResult:
    """
    Final pipeline result.
    """

    def __init__(

        self

    ):

        self.success = False

        self.prompt = ""

        self.diagnostics = {}

        self.errors = []

    # -----------------------------------------------------

    def ok(

        self,

        prompt,

        diagnostics

    ):

        self.success = True

        self.prompt = prompt

        self.diagnostics = diagnostics

    # -----------------------------------------------------

    def fail(

        self,

        message

    ):

        self.success = False

        self.errors.append(

            message

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<ExecutionResult success={self.success}>"

        )