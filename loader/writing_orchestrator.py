from pathlib import Path
import sys


class WritingOrchestrator:
    """
    Writing Orchestrator

    Responsible for organizing the order that writing
    skills are injected into the final prompt.

    Future versions can execute multi-pass pipelines.

    Current Version:
        - Removes duplicates
        - Orders important skills
        - Leaves unknown skills at the end
    """

    PRIORITY = [

        "Intent Analyzer",

        "Proposal Writer",
        "Resume Writer",
        "Email Writer",
        "Blog Writer",
        "SEO Writer",
        "Technical Writer",

        "Grammar Editor",
        "Style Matcher",
        "Tone Analyzer",
        "Audience Detector",
        "Readability Analyzer",

        "Quality Reviewer",
        "Consistency Checker",

        "Revision Manager"

    ]


    def __init__(self):

        self.priority_lookup = {

            name.lower(): index

            for index, name

            in enumerate(self.PRIORITY)

        }


    # ---------------------------------------------------------

    def _log(self, *args):

        print(

            *args,

            file=sys.stderr,

            flush=True

        )


    # ---------------------------------------------------------

    def _skill_name(self, path):

        if isinstance(path, Path):

            name = path.stem

        else:

            name = str(path)

        name = name.replace(".skill", "")

        return name.strip()


    # ---------------------------------------------------------

    def _priority(self, path):

        name = self._skill_name(path).lower()

        return self.priority_lookup.get(

            name,

            9999

        )


    # ---------------------------------------------------------

    def organize(

        self,

        skills

    ):

        ordered = []

        seen = set()


        for skill in skills:

            key = str(skill)

            if key in seen:

                continue

            seen.add(key)

            ordered.append(skill)


        ordered.sort(

            key=self._priority

        )


        self._log()

        self._log(

            "========== WRITING ORCHESTRATOR =========="

        )

        self._log(

            "Execution Order:"

        )


        for index, skill in enumerate(ordered, start=1):

            self._log(

                f"{index}.",

                self._skill_name(skill)

            )


        self._log(

            "=========================================="

        )

        self._log()


        return ordered


    # ---------------------------------------------------------

    def diagnostics(

        self,

        skills

    ):

        return {

            "count": len(skills),

            "skills": [

                self._skill_name(skill)

                for skill in skills

            ]

        }