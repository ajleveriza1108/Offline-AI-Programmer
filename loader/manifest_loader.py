import json
import sys
from pathlib import Path


class ManifestLoader:
    """
    Loads and validates module manifest.json files.

    Every module must have:

        manifest.json

    This class validates the manifest before the
    runtime accepts the module.
    """

    REQUIRED_FIELDS = [

        "id",
        "name",
        "version",
        "enabled",
        "autoload"

    ]

    def __init__(self):

        self.errors = []

    # ---------------------------------------------------------

    def clear(self):

        self.errors = []

    # ---------------------------------------------------------

    def load(self, module_path):

        self.clear()

        module_path = Path(module_path)

        manifest = module_path / "manifest.json"

        if not manifest.exists():

            self.errors.append(

                "manifest.json not found"

            )
            print(f"[ManifestLoader] Error: manifest.json not found in {module_path}", file=sys.stderr, flush=True)
            return None

        try:

            data = json.loads(

                manifest.read_text(

                    encoding="utf-8"

                )

            )

        except Exception as ex:

            self.errors.append(

                str(ex)

            )
            print(f"[ManifestLoader] Exception parsing {manifest}: {ex}", file=sys.stderr, flush=True)
            return None

        if not self.validate(data):
            
            print(f"[ManifestLoader] Validation failed for {manifest}. Errors: {self.errors}", file=sys.stderr, flush=True)
            return None

        data["path"] = module_path

        return data

    # ---------------------------------------------------------

    def validate(self, manifest):

        valid = True

        for field in self.REQUIRED_FIELDS:

            if field not in manifest:

                self.errors.append(

                    f"Missing '{field}'"

                )

                valid = False

        return valid

    # ---------------------------------------------------------

    def runtime_enabled(

        self,

        manifest

    ):

        runtime = manifest.get(

            "runtime",

            {}

        )

        return runtime.get(

            "enabled",

            False

        )

    # ---------------------------------------------------------

    def required_files(

        self,

        manifest

    ):

        return manifest.get(

            "required_files",

            []

        )

    # ---------------------------------------------------------

    def verify_required_files(

        self,

        manifest

    ):

        root = Path(

            manifest["path"]

        )

        missing = []

        for file in self.required_files(

            manifest

        ):

            if not (

                root / file

            ).exists():

                missing.append(

                    file

                )

        return missing

    # ---------------------------------------------------------

    def is_valid(

        self,

        module_path

    ):

        manifest = self.load(

            module_path

        )

        if manifest is None:

            return False

        missing = self.verify_required_files(

            manifest

        )

        if missing:

            self.errors.extend(

                missing

            )
            print(f"[ManifestLoader] Missing required files in {module_path}: {missing}", file=sys.stderr, flush=True)
            return False

        return True

    # ---------------------------------------------------------

    def diagnostics(

        self,

        module_path

    ):

        ok = self.is_valid(

            module_path

        )

        return {

            "valid": ok,

            "errors": self.errors

        }

    # ---------------------------------------------------------

    def summary(

        self,

        module_path

    ):

        manifest = self.load(

            module_path

        )

        if manifest is None:

            return None

        return {

            "id": manifest.get("id"),

            "name": manifest.get("name"),

            "version": manifest.get("version"),

            "enabled": manifest.get("enabled"),

            "autoload": manifest.get("autoload"),

            "runtime": self.runtime_enabled(

                manifest

            )

        }