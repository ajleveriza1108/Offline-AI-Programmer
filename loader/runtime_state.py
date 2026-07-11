from __future__ import annotations


class RuntimeState:

    """
    Runtime execution state.
    """

    def __init__(self):

        self.reset()

    # -----------------------------------------------------

    def reset(self):

        self.module = None

        self.intent = None

        self.skills = []

        self.resources = []

        self.prompt = ""

        self.finished = False

    # -----------------------------------------------------

    def complete(self):

        self.finished = True

    # -----------------------------------------------------

    def __repr__(self):

        return (

            f"<RuntimeState finished={self.finished}>"

        )