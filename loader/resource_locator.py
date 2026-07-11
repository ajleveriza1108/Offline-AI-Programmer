from __future__ import annotations

from pathlib import Path


class ResourceLocator:
    """
    ====================================================

    Resource Locator

    Finds resources inside a module.

    ====================================================
    """

    DEFAULT_FOLDERS = (

        "System",
        "Engine",
        "Intelligence",
        "Knowledge",
        "Templates",
        "Examples",
        "Personas",
        "Styles",
        "Workflows",
        "Quality Rules",
        "Output Formats",
        "Skills",
        "Evaluator"

    )

    def locate(

        self,

        module_path

    ):

        module_path = Path(

            module_path

        )

        files = []

        for folder in self.DEFAULT_FOLDERS:

            directory = module_path / folder

            if not directory.exists():

                continue

            files.extend(

                sorted(

                    directory.rglob(

                        "*.md"

                    )

                )

            )

        return files

    # -----------------------------------------------------

    def __call__(

        self,

        module_path

    ):

        return self.locate(

            module_path

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceLocator>"