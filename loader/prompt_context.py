from __future__ import annotations


class PromptContext:
    """
    ====================================================

    Prompt Context

    Shared context used while building prompts.

    ====================================================
    """

    def __init__(self):

        self.reset()

    # -----------------------------------------------------

    def reset(self):

        self.system = []

        self.skills = []

        self.persona = None

        self.template = None

        self.context = []

        self.user_prompt = ""

    # -----------------------------------------------------

    def add_system(self, text):

        self.system.append(text)

    # -----------------------------------------------------

    def add_skill(self, text):

        self.skills.append(text)

    # -----------------------------------------------------

    def add_context(self, text):

        self.context.append(text)

    # -----------------------------------------------------

    def build(self):

        return {

            "system": self.system,

            "skills": self.skills,

            "persona": self.persona,

            "template": self.template,

            "context": self.context,

            "user_prompt": self.user_prompt

        }

    # -----------------------------------------------------

    def __repr__(self):

        return "<PromptContext>"