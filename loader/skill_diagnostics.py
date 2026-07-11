from __future__ import annotations

from datetime import datetime


class SkillDiagnostics:
    """
    ====================================================

    Skill Diagnostics

    Produces runtime diagnostics for the AI engine.

    ====================================================
    """

    def __init__(

        self,

        runtime

    ):

        self.runtime = runtime

    # -----------------------------------------------------

    def analyze(

        self,

        prompt,

        context=""

    ):

        intents = self.runtime.classify(

            prompt

        )

        skills = self.runtime.resolve(

            prompt

        )

        final_prompt = self.runtime.build(

            prompt,

            context

        )

        return {

            "timestamp": datetime.utcnow().isoformat(),

            "ready": self.runtime.ready,

            "prompt": prompt,

            "context_length": len(

                context

            ),

            "detected_intents": intents,

            "skill_count": len(

                skills

            ),

            "skills": [

                {

                    "name": skill.name,

                    "priority": skill.priority,

                    "dependencies": skill.dependencies,

                    "category": skill.category,

                    "enabled": skill.enabled

                }

                for skill in skills

            ],

            "prompt_length": len(

                final_prompt

            ),

            "estimated_tokens": len(

                final_prompt

            ) // 4

        }

    # -----------------------------------------------------

    def summary(

        self,

        prompt,

        context=""

    ):

        report = self.analyze(

            prompt,

            context

        )

        return {

            "ready": report["ready"],

            "skill_count": report["skill_count"],

            "prompt_length": report["prompt_length"],

            "estimated_tokens": report["estimated_tokens"]

        }

    # -----------------------------------------------------

    def print(

        self,

        prompt,

        context=""

    ):

        report = self.analyze(

            prompt,

            context

        )

        print()

        print("=" * 60)

        print("AI SKILL ENGINE DIAGNOSTICS")

        print("=" * 60)

        print()

        print(

            "Ready:",

            report["ready"]

        )

        print(

            "Prompt Length:",

            report["prompt_length"]

        )

        print(

            "Estimated Tokens:",

            report["estimated_tokens"]

        )

        print()

        print("Skills")

        print("------")

        for skill in report["skills"]:

            print(

                "-",

                skill["name"]

            )

        print()

        return report

    # -----------------------------------------------------

    def __call__(

        self,

        prompt,

        context=""

    ):

        return self.analyze(

            prompt,

            context

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<SkillDiagnostics>"