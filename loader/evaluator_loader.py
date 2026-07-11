from pathlib import Path


class EvaluatorLoader:

    def load(self, module_path: Path):

        evaluators = []

        folder = module_path / "Evaluator"

        if not folder.exists():

            return evaluators

        for file in sorted(folder.rglob("*.md")):

            evaluators.append(file)

        return evaluators