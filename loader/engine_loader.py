from pathlib import Path


class EngineLoader:

    def load(self, module_path: Path):

        engine = []

        folder = module_path / "Engine"

        if not folder.exists():

            return engine

        for file in sorted(folder.rglob("*.md")):

            engine.append(file)

        return engine