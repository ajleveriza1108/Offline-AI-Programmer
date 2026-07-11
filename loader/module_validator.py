from __future__ import annotations

from pathlib import Path


class ModuleValidator:
    """
    ====================================================

    Module Validator

    Validates an AI module before loading.

    ====================================================
    """

    REQUIRED = (

        "manifest.json",

        "skills.json"

    )

    def validate(

        self,

        module_path

    ):

        module_path = Path(

            module_path

        )

        report = {

            "valid": True,

            "missing": []

        }

        for filename in self.REQUIRED:

            file = module_path / filename

            if not file.exists():

                report["missing"].append(

                    filename

                )

                report["valid"] = False

        return report

    # -----------------------------------------------------

    def __call__(

        self,

        module_path

    ):

        return self.validate(

            module_path

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ModuleValidator>"