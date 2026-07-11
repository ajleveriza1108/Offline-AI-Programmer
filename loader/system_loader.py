from pathlib import Path


class SystemLoader:

    def load(self, module_path: Path):

        system = []

        folder = module_path / "System"

        if not folder.exists():

            return system

        for file in sorted(folder.rglob("*.md")):

            system.append(file)

        return system