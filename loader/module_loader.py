from pathlib import Path
import json
import sys


class ModuleLoader:
    """
    Automatically discovers every AI module.

    Example:

        Skills/
            Writing Assistant/
            Coding Assistant/
            Office Assistant/
            Research Assistant/

    No runtime changes are required when a new module is added.
    """

    def __init__(self):

        self.modules = {}

    # ---------------------------------------------------------

    def discover(self, skills_root):

        skills_root = Path(skills_root)

        self.modules = {}

        if not skills_root.exists():
            print(f"[ModuleLoader] WARNING: Skills root folder not found at {skills_root}", file=sys.stderr, flush=True)
            return self.modules

        for directory in sorted(skills_root.iterdir()):

            if not directory.is_dir():

                continue

            manifest = directory / "manifest.json"

            if not manifest.exists():

                continue

            try:

                data = json.loads(

                    manifest.read_text(

                        encoding="utf-8"

                    )

                )

            except Exception as e:
                
                # LOUD FAILURE: Stop swallowing JSON errors silently
                print(f"[ModuleLoader] JSON PARSE ERROR in {manifest}: {e}", file=sys.stderr, flush=True)
                continue

            module = {

                "id": data.get(

                    "id",

                    directory.name

                ),

                "name": data.get(

                    "name",

                    directory.name

                ),

                "display_name": data.get(

                    "display_name",

                    directory.name

                ),

                "description": data.get(

                    "description",

                    ""

                ),

                "version": data.get(

                    "version",

                    "1.0.0"

                ),

                "enabled": data.get(

                    "enabled",

                    True

                ),

                "autoload": data.get(

                    "autoload",

                    True

                ),

                "priority": data.get(

                    "priority",

                    100

                ),

                "path": directory,

                "manifest": manifest

            }

            self.modules[module["id"]] = module

        return self.modules

    # ---------------------------------------------------------

    def enabled_modules(self):

        return {

            k: v

            for k, v in self.modules.items()

            if v["enabled"]

        }

    # ---------------------------------------------------------

    def autoload_modules(self):

        return {

            k: v

            for k, v in self.modules.items()

            if v["autoload"]

        }

    # ---------------------------------------------------------

    def get(self, module_id):

        return self.modules.get(module_id)

    # ---------------------------------------------------------

    def names(self):

        return [

            module["name"]

            for module in self.modules.values()

        ]

    # ---------------------------------------------------------

    def statistics(self):

        return {

            "modules": len(

                self.modules

            ),

            "enabled": len(

                self.enabled_modules()

            ),

            "autoload": len(

                self.autoload_modules()

            )

        }