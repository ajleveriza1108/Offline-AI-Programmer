from __future__ import annotations


class EngineHealth:
    """
    ====================================================

    Engine Health

    Performs health checks on the AI Skill Engine.

    ====================================================
    """

    def __init__(

        self,

        runtime

    ):

        self.runtime = runtime

    # -----------------------------------------------------

    def check(

        self

    ):

        return {

            "runtime_ready":

                self.runtime.ready,

            "skill_registry":

                len(

                    self.runtime.router.registry

                ),

            "intent_classifier":

                self.runtime.classifier is not None,

            "prompt_builder":

                self.runtime.builder is not None,

            "dependency":

                self.runtime.dependency is not None

        }

    # -----------------------------------------------------

    def healthy(

        self

    ):

        report = self.check()

        return all(

            report.values()

        )

    # -----------------------------------------------------

    def __call__(

        self

    ):

        return self.check()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<EngineHealth>"