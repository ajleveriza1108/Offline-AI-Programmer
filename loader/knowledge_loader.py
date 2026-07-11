from pathlib import Path


class KnowledgeLoader:

    def load(self, module_path: Path):

        knowledge = []

        folder = module_path / "Knowledge"

        if not folder.exists():

            return knowledge

        for file in sorted(folder.rglob("*.md")):

            knowledge.append(file)

        return knowledge