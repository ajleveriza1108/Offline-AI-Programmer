from pathlib import Path

from manifest_loader import ManifestLoader
from module_loader import ModuleLoader


class Bootstrap:

    def __init__(self, root):

        self.root = Path(root)

        self.modules = {}

        self.manifest_loader = ManifestLoader()

        self.module_loader = ModuleLoader()

    # ---------------------------------------------------------

    def boot(self):

        skills_root = self.root / "Skills"

        discovered = self.module_loader.discover(
            skills_root
        )

        for module in discovered.values():

            manifest = self.manifest_loader.load(
                module["path"]
            )

            if manifest is None:

                continue

            if not manifest.get(
                "enabled",
                True
            ):

                continue

            self.modules[
                manifest["id"]
            ] = {

                "manifest": manifest,

                "path": module["path"]

            }

        return self.modules

    # ---------------------------------------------------------

    def get(self, module_id):

        return self.modules.get(module_id)

    # ---------------------------------------------------------

    def all(self):

        return self.modules

    # ---------------------------------------------------------

    def count(self):

        return len(self.modules)

    # ---------------------------------------------------------

    def names(self):

        return [

            module["manifest"]["name"]

            for module in self.modules.values()

        ]