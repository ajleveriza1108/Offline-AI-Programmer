from __future__ import annotations

import json
from pathlib import Path


class ModuleRegistry:
    """
    Module Registry

    Discovers every AI module automatically.

    """

    def __init__(self):

        self.modules = {}

    # -----------------------------------------------------

    def clear(self):

        self.modules.clear()

    # -----------------------------------------------------

    def discover(

        self,

        skills_root

    ):

        self.clear()

        skills_root = Path(

            skills_root

        )

        if not skills_root.exists():

            return self.modules

        for directory in sorted(

            skills_root.iterdir()

        ):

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

            except Exception:

                continue

            module_id = data.get(

                "id",

                directory.name.lower()

            )

            self.modules[module_id] = {

                "path": directory,

                "manifest": data

            }

        return self.modules

    # -----------------------------------------------------

    def get(

        self,

        module_id

    ):

        return self.modules.get(

            module_id

        )

    # -----------------------------------------------------

    def exists(

        self,

        module_id

    ):

        return module_id in self.modules

    # -----------------------------------------------------

    def names(

        self

    ):

        return sorted(

            self.modules.keys()

        )

    # -----------------------------------------------------

    def enabled(

        self

    ):

        return {

            k: v

            for k, v in self.modules.items()

            if v["manifest"].get(

                "enabled",

                True

            )

        }

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.modules

        )

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.modules.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return f"<ModuleRegistry modules={len(self.modules)}>"