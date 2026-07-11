from __future__ import annotations

import json
from pathlib import Path


class ResourceManifest:
    """
    ====================================================

    Resource Manifest

    Reads module resource manifests.

    ====================================================
    """

    def load(

        self,

        module_path

    ):

        manifest = Path(

            module_path

        ) / "manifest.json"

        if not manifest.exists():

            return {}

        try:

            return json.loads(

                manifest.read_text(

                    encoding="utf-8"

                )

            )

        except Exception:

            return {}

    # -----------------------------------------------------

    def directories(

        self,

        module_path

    ):

        manifest = self.load(

            module_path

        )

        return manifest.get(

            "directories",

            {}

        )

    # -----------------------------------------------------

    def __call__(

        self,

        module_path

    ):

        return self.load(

            module_path

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceManifest>"