from __future__ import annotations

from collections import deque


class SkillHistory:
    """
    ====================================================

    Skill History

    Stores recent executions.

    ====================================================
    """

    def __init__(

        self,

        limit=100

    ):

        self.limit = limit

        self.history = deque(

            maxlen=limit

        )

    # -----------------------------------------------------

    def add(

        self,

        prompt,

        skills

    ):

        self.history.append(

            {

                "prompt": prompt,

                "skills": [

                    skill.name

                    for skill

                    in skills

                ]

            }

        )

    # -----------------------------------------------------

    def last(

        self,

        count=10

    ):

        return list(

            self.history

        )[-count:]

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.history.clear()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.history

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<SkillHistory entries={len(self.history)}>"
        )