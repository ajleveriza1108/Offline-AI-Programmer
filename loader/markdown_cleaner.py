from __future__ import annotations

import re


class MarkdownCleaner:
    """
    Removes markdown noise before PromptBuilder.
    """

    def clean(

        self,

        text

    ):

        text = self.remove_yaml(

            text

        )

        text = self.remove_comments(

            text

        )

        text = self.remove_duplicate_rules(

            text

        )

        text = self.normalize_blank_lines(

            text

        )

        return text.strip()

    # -----------------------------------------------------

    def remove_yaml(

        self,

        text

    ):

        return re.sub(

            r"(?s)^---.*?---\s*",

            "",

            text

        )

    # -----------------------------------------------------

    def remove_comments(

        self,

        text

    ):

        return re.sub(

            r"<!--.*?-->",

            "",

            text,

            flags=re.S

        )

    # -----------------------------------------------------

    def remove_duplicate_rules(

        self,

        text

    ):

        seen = set()

        output = []

        for line in text.splitlines():

            key = line.strip()

            if key == "---":

                if key in seen:

                    continue

                seen.add(key)

            output.append(line)

        return "\n".join(output)

    # -----------------------------------------------------

    def normalize_blank_lines(

        self,

        text

    ):

        return re.sub(

            r"\n{3,}",

            "\n\n",

            text

        )

    # -----------------------------------------------------

    def __call__(

        self,

        text

    ):

        return self.clean(

            text

        )