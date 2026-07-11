from __future__ import annotations


class ExecutionContext:
    """
    Shared context during one pipeline execution.
    """

    def __init__(

        self

    ):

        self.clear()

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.user_prompt = ""

        self.module = None

        self.intent = []

        self.skills = []

        self.resources = []

        self.final_prompt = ""

        self.metadata = {}

    # -----------------------------------------------------

    def update(

        self,

        **kwargs

    ):

        for key, value in kwargs.items():

            setattr(

                self,

                key,

                value

            )

    # -----------------------------------------------------

    def as_dict(

        self

    ):

        return {

            "user_prompt": self.user_prompt,

            "module": self.module,

            "intent": self.intent,

            "skills": self.skills,

            "resources": self.resources,

            "final_prompt": self.final_prompt,

            "metadata": self.metadata

        }

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ExecutionContext>"