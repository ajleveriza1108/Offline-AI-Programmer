from pathlib import Path


class DirectoryLoader:
    """
    Optimized directory loader.

    - Loads only requested folders.
    - Returns deterministic ordering.
    - Ignores hidden files.
    - Ignores temporary files.
    """

    LOAD_ORDER = [

        "System",

        "Engine",

        "Intelligence",

        "Knowledge",

        "Skills",

        "Templates",

        "Examples",

        "Personas",

        "Styles",

        "Workflows",

        "Quality Rules",

        "Output Formats",

        "Evaluator"

    ]

    DEFAULT_EXTENSIONS = (".md",)

    def __init__(self, module_path):

        self.module_path = Path(module_path)

    # ---------------------------------------------------------

    def exists(self, folder):

        return (self.module_path / folder).exists()

    # ---------------------------------------------------------

    def _valid(self, file: Path):

        if not file.is_file():
            return False

        if file.name.startswith("."):
            return False

        if file.name.startswith("~"):
            return False

        if file.suffix.lower() not in (
            ".md",
            ".json"
        ):
            return False

        return True

    # ---------------------------------------------------------

    def load(

        self,

        folder,

        extensions=None

    ):

        if extensions is None:

            extensions = self.DEFAULT_EXTENSIONS

        folder = self.module_path / folder

        if not folder.exists():

            return []

        files = []

        seen = set()

        for ext in extensions:

            for file in sorted(

                folder.rglob(f"*{ext}")

            ):

                if not self._valid(file):

                    continue

                key = str(

                    file.resolve()

                )

                if key in seen:

                    continue

                seen.add(key)

                files.append(file)

        return files

    # ---------------------------------------------------------

    def load_markdown(

        self,

        folder

    ):

        return self.load(

            folder,

            (".md",)

        )

    # ---------------------------------------------------------

    def load_json(

        self,

        folder

    ):

        return self.load(

            folder,

            (".json",)

        )

    # ---------------------------------------------------------

    def load_all(self):

        data = {}

        for folder in self.LOAD_ORDER:

            data[folder] = self.load(folder)

        return data

    # ---------------------------------------------------------

    def load_everything(self):

        files = []

        seen = set()

        for folder in self.LOAD_ORDER:

            for file in self.load(folder):

                key = str(

                    file.resolve()

                )

                if key in seen:

                    continue

                seen.add(key)

                files.append(file)

        return files

    # ---------------------------------------------------------

    def statistics(self):

        stats = {}

        total = 0

        for folder in self.LOAD_ORDER:

            count = len(

                self.load(folder)

            )

            stats[folder] = count

            total += count

        stats["Total"] = total

        return stats

    # ---------------------------------------------------------

    def count(self):

        return sum(

            len(self.load(folder))

            for folder in self.LOAD_ORDER

        )