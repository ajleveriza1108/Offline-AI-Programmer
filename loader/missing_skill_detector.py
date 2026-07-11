from __future__ import annotations


class MissingSkillDetector:
    """
    ====================================================

    Missing Skill Detector

    Detects missing dependency skills.

    ====================================================
    """

    def __init__(

        self,

        registry

    ):

        self.registry = registry

    # -----------------------------------------------------

    def detect(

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

    def passed(

        self

    ):

        return len(

            self.detect()

        ) == 0

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.detect()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<MissingSkillDetector>"