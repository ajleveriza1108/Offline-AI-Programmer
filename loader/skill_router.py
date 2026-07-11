from __future__ import annotations

import sys
from pathlib import Path

try:

    from .intent_classifier import IntentClassifier
    from .skill_ranker import SkillRanker
    from .skill_registry import SkillRegistry

except ImportError:

    from intent_classifier import IntentClassifier
    from skill_ranker import SkillRanker
    from skill_registry import SkillRegistry


class SkillRouter:
    """
    ====================================================

    Skill Router v2

    Flow

    Prompt
        ↓
    Intent Classifier
        ↓
    Skill Registry
        ↓
    Skill Ranker
        ↓
    Best Skills
        ↓
    Dependency Loader

    ====================================================
    """

    DEFAULT_LIMIT = 8

    def __init__(self):

        self.registry = SkillRegistry()

        self.classifier = IntentClassifier()

        self.ranker = SkillRanker()

        self._ready = False

    # -----------------------------------------------------

    def initialize(

        self,

        module_path

    ):

        if isinstance(module_path, str):

            module_path = Path(module_path)

        self.registry.discover(module_path)

        self._ready = True

        return self

    # -----------------------------------------------------

    def _log(self, *args):

        print(

            *args,

            file=sys.stderr,

            flush=True

        )
    # -----------------------------------------------------

    def route(

        self,

        prompt,

        limit=None

    ):

        if not self._ready:

            raise RuntimeError(

                "SkillRouter not initialized."

            )

        if limit is None:

            limit = self.DEFAULT_LIMIT

        intent_data = self.classifier.extract(

            prompt

        )

        ranked = self.ranker(

            self.registry,

            prompt,

            intent_data["intents"],

            limit=len(

                self.registry

            )

        )

        ranked = [

            skill

            for skill in ranked

            if skill.enabled

        ]

        ranked = ranked[:limit]

        self._log()

        self._log(

            "========== SKILL ROUTER =========="

        )

        self._log(

            "Primary:",

            intent_data["primary"]

        )

        self._log(

            "Detected:",

            ", ".join(

                intent_data["intents"]

            )

        )

        self._log()

        for skill in ranked:

            self._log(

                f"{skill.score:>4}",

                skill.name

            )

        self._log()

        self._log(

            "=================================="

        )

        self._log()

        return ranked
    # -----------------------------------------------------

    def route_with_scores(

        self,

        prompt,

        limit=None

    ):

        skills = self.route(

            prompt,

            limit

        )

        return [

            {

                "name": skill.name,

                "score": skill.score,

                "priority": skill.priority,

                "dependencies": skill.dependencies

            }

            for skill in skills

        ]

    # -----------------------------------------------------

    def primary(

        self,

        prompt

    ):

        skills = self.route(

            prompt,

            limit=1

        )

        if skills:

            return skills[0]

        return None

    # -----------------------------------------------------

    def names(

        self,

        prompt,

        limit=None

    ):

        return [

            skill.name

            for skill in self.route(

                prompt,

                limit

            )

        ]

    # -----------------------------------------------------

    def paths(

        self,

        prompt,

        limit=None

    ):

        return [

            skill.path

            for skill in self.route(

                prompt,

                limit

            )

        ]
    # -----------------------------------------------------

    def diagnostics(

        self,

        prompt,

        limit=None

    ):

        intent = self.classifier.extract(

            prompt

        )

        ranked = self.route(

            prompt,

            limit

        )

        return {

            "primary": intent["primary"],

            "intents": intent["intents"],

            "skills": [

                {

                    "name": skill.name,

                    "score": skill.score,

                    "priority": skill.priority,

                    "categories": skill.category,

                    "actions": skill.actions,

                    "tags": skill.tags,

                    "dependencies": skill.dependencies

                }

                for skill in ranked

            ]

        }

    # -----------------------------------------------------

    def explain(

        self,

        prompt,

        limit=None

    ):

        self._log()

        self._log(

            "========== SKILL ROUTER =========="

        )

        report = self.diagnostics(

            prompt,

            limit

        )

        self._log(

            "Primary Intent:",

            report["primary"]

        )

        self._log(

            "Detected Intents:",

            ", ".join(

                report["intents"]

            )

        )

        self._log()

        for skill in report["skills"]:

            self._log(

                f"{skill['score']:>4}",

                skill["name"]

            )

        self._log()

        self._log(

            "=================================="

        )

        self._log()

        return report
    # -----------------------------------------------------

    def exists(

        self,

        skill_name

    ):

        return self.registry.exists(

            skill_name

        )

    # -----------------------------------------------------

    def get(

        self,

        skill_name

    ):

        return self.registry.get(

            skill_name

        )

    # -----------------------------------------------------

    def all(self):

        return self.registry.all()

    # -----------------------------------------------------

    def reload(

        self,

        module_path

    ):

        self.initialize(

            module_path

        )

        return self

    # -----------------------------------------------------

    def statistics(self):

        return {

            "registry": self.registry.statistics(),

            "skills": len(

                self.registry

            ),

            "ready": self._ready

        }

    # -----------------------------------------------------

    def export(

        self,

        output_file

    ):

        self.registry.export_json(

            output_file

        )

    # -----------------------------------------------------

    def __len__(self):

        return len(

            self.registry

        )

    # -----------------------------------------------------

    def __contains__(

        self,

        item

    ):

        return self.registry.exists(

            item

        )

    # -----------------------------------------------------

    def __iter__(self):

        return iter(

            self.registry

        )
    # -----------------------------------------------------

    def __call__(

        self,

        prompt,

        limit=None

    ):

        return self.route(

            prompt,

            limit

        )

    # -----------------------------------------------------

    def close(self):

        self.registry.clear()

        self._ready = False

    # -----------------------------------------------------

    def reset(self):

        self.close()

        return self

    # -----------------------------------------------------

    @property
    def ready(self):

        return self._ready

    # -----------------------------------------------------

    @property
    def registry_size(self):

        return len(

            self.registry

        )

    # -----------------------------------------------------

    @property
    def skills(self):

        return self.registry.all()

    # -----------------------------------------------------

    @property
    def categories(self):

        return self.registry.categories()

    # -----------------------------------------------------

    @property
    def actions(self):

        return self.registry.actions()

    # -----------------------------------------------------

    @property
    def tags(self):

        return self.registry.tags()

    # -----------------------------------------------------

    def __repr__(self):

        return (

            "<SkillRouter "

            f"skills={len(self.registry)} "

            f"ready={self._ready}>"

        )