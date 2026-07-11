from pathlib import Path


class IntelligenceLoader:

    def load(self, module_path: Path):

        intelligence = []

        folder = module_path / "Intelligence"

        if not folder.exists():

            return intelligence

        for file in sorted(folder.rglob("*.md")):

            intelligence.append(file)

        return intelligence