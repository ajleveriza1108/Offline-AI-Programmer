from pathlib import Path


class DependencyManager:

    REQUIRED_FILES = [

        "manifest.json",

        "skills.json"

    ]

    # ----------------------------------------------------

    def check(self, module_path: Path):

        missing = []

        for item in self.REQUIRED_FILES:

            file = module_path / item

            if not file.exists():

                missing.append(item)

        return missing

    # ----------------------------------------------------

    def validate(self, module_path: Path):

        missing = self.check(module_path)

        if missing:

            raise FileNotFoundError(

                f"{module_path.name} missing: "

                + ", ".join(missing)

            )

        return True