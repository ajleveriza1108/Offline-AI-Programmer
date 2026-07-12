from __future__ import annotations

import importlib.util
import json
import py_compile
import subprocess
import sys
import types
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


EXPECTED_SKILLS = 49
EXPECTED_PERSONAS = 9
EXPECTED_ADVANCED_WORKFLOWS = 10

LOADER_FILES = (
    "intent_classifier.py",
    "skill_ranker.py",
    "skill_router.py",
    "persona_loader.py",
    "workflow_loader.py",
    "prompt_builder.py",
)


def fail(message: str) -> None:
    raise AssertionError(message)


def read_object(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        fail(f"Missing JSON file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in {path}: {exc}")
    if not isinstance(data, dict):
        fail(f"Expected a JSON object in {path}")
    return data


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        fail(f"Could not create import spec for {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@dataclass
class MiniSkill:
    name: str
    path: Path
    category: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    priority: int = 50
    enabled: bool = True
    dependencies: List[str] = field(default_factory=list)
    description: str = ""
    aliases: List[str] = field(default_factory=list)
    score: float = 0.0


class MiniRegistry:
    def __init__(self, module_root: Path) -> None:
        self.module_path = module_root
        self.skills: Dict[str, MiniSkill] = {}

        registry = read_object(module_root / "skills.json")
        entries = registry.get("skills")
        if not isinstance(entries, list):
            fail("skills.json must contain a skills list")

        for entry in entries:
            if not isinstance(entry, dict):
                fail("Every skill registry entry must be an object")
            relative = str(entry.get("file") or entry.get("path") or "").strip()
            name = str(entry.get("name") or "").strip()
            if not relative or not name:
                fail(f"Skill entry is missing a name or file: {entry}")

            path = module_root / relative
            if not path.is_file():
                fail(f"Registered skill file is missing: {relative}")

            skill = MiniSkill(
                name=name,
                path=path,
                category=list(entry.get("category", []) or []),
                actions=list(entry.get("actions", []) or []),
                tags=list(entry.get("tags", []) or []),
                priority=int(entry.get("priority", 50)),
                enabled=bool(entry.get("enabled", True)),
                dependencies=list(entry.get("dependencies", []) or []),
                description=str(entry.get("description") or ""),
                aliases=list(entry.get("aliases", []) or []),
            )
            self.skills[self._key(name)] = skill

    @staticmethod
    def _key(value: Any) -> str:
        return " ".join(
            str(value or "")
            .strip()
            .lower()
            .replace("_", " ")
            .replace("-", " ")
            .split()
        )

    def get(self, name: Any) -> Optional[MiniSkill]:
        return self.skills.get(self._key(name))

    def enabled(self) -> List[MiniSkill]:
        return [skill for skill in self.skills.values() if skill.enabled]

    def all(self) -> List[MiniSkill]:
        return list(self.skills.values())

    def statistics(self) -> Dict[str, int]:
        return {
            "skills": len(self.skills),
            "enabled": len(self.enabled()),
        }

    def categories(self) -> List[str]:
        return sorted({
            value
            for skill in self.skills.values()
            for value in skill.category
        })

    def actions(self) -> List[str]:
        return sorted({
            value
            for skill in self.skills.values()
            for value in skill.actions
        })

    def tags(self) -> List[str]:
        return sorted({
            value
            for skill in self.skills.values()
            for value in skill.tags
        })

    def __len__(self) -> int:
        return len(self.skills)

    def __iter__(self):
        return iter(self.skills.values())


class MiniRouter:
    def __init__(self, registry, classifier, ranker, module_root: Path) -> None:
        self.registry = registry
        self.classifier = classifier
        self.ranker = ranker
        self.module_path = module_root
        self.ready = True

    def route(self, prompt: str, limit: int = 4):
        intents = self.classifier.extract(prompt)
        return self.ranker(
            self.registry,
            prompt,
            intents.get("intents", []),
            limit=limit,
        )


def load_replacement_modules(loader_root: Path):
    names = (
        "intent_classifier",
        "skill_ranker",
        "persona_loader",
        "workflow_loader",
        "prompt_builder",
    )
    previous = {name: sys.modules.get(name) for name in (*names, "skill_router")}

    try:
        intent_module = load_module(
            "intent_classifier",
            loader_root / "intent_classifier.py",
        )
        ranker_module = load_module(
            "skill_ranker",
            loader_root / "skill_ranker.py",
        )
        persona_module = load_module(
            "persona_loader",
            loader_root / "persona_loader.py",
        )
        workflow_module = load_module(
            "workflow_loader",
            loader_root / "workflow_loader.py",
        )

        stub = types.ModuleType("skill_router")
        stub.SkillRouter = object
        sys.modules["skill_router"] = stub

        prompt_module = load_module(
            "prompt_builder",
            loader_root / "prompt_builder.py",
        )

        return (
            intent_module,
            ranker_module,
            persona_module,
            workflow_module,
            prompt_module,
            previous,
        )
    except Exception:
        for name, value in previous.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value
        raise


def restore_modules(previous: Dict[str, Any]) -> None:
    for name, value in previous.items():
        if value is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = value


def validate_standalone(module_root: Path, loader_root: Path) -> None:
    (
        intent_module,
        ranker_module,
        persona_module,
        workflow_module,
        prompt_module,
        previous,
    ) = load_replacement_modules(loader_root)

    try:
        registry = MiniRegistry(module_root)
        if len(registry) != EXPECTED_SKILLS:
            fail(
                f"Expected {EXPECTED_SKILLS} skills, found {len(registry)}"
            )

        classifier = intent_module.IntentClassifier()
        classifier.load_config(module_root / "routing_config.json")
        ranker = ranker_module.SkillRanker()
        router = MiniRouter(registry, classifier, ranker, module_root)

        personas = persona_module.PersonaLoader(module_root)
        workflows = workflow_module.WorkflowLoader(module_root)

        if len(personas) != EXPECTED_PERSONAS:
            fail(
                f"Expected {EXPECTED_PERSONAS} personas, found {len(personas)}"
            )

        workflow_registry = read_object(module_root / "workflows.json")
        advanced_workflows = workflow_registry.get("workflows")
        if not isinstance(advanced_workflows, list):
            fail("workflows.json must contain a workflows list")
        if len(advanced_workflows) != EXPECTED_ADVANCED_WORKFLOWS:
            fail(
                "Expected "
                f"{EXPECTED_ADVANCED_WORKFLOWS} advanced workflows, "
                f"found {len(advanced_workflows)}"
            )

        expectations = json.loads(
            (
                module_root
                / "Test"
                / "phase7_routing_expectations.json"
            ).read_text(encoding="utf-8-sig")
        )
        if not isinstance(expectations, list) or not expectations:
            fail("Phase 7 routing expectations are missing")

        for index, case in enumerate(expectations, 1):
            prompt = str(case["prompt"])
            intent_data = classifier.extract(prompt)
            skills = router.route(prompt, limit=6)
            persona = personas.select(
                prompt,
                intent_data.get("intents", []),
                skills,
            )
            workflow = workflows.select(
                prompt,
                intent_data.get("intents", []),
                skills,
                persona,
            )

            actual = {
                "intent": intent_data.get("primary"),
                "skill": skills[0].name if skills else None,
                "persona": persona.name if persona else None,
                "workflow": workflow.name if workflow else None,
            }
            expected = {
                "intent": case.get("intent"),
                "skill": case.get("skill"),
                "persona": case.get("persona"),
                "workflow": case.get("workflow"),
            }
            if actual != expected:
                fail(
                    f"Routing case {index} failed.\n"
                    f"Prompt: {prompt}\n"
                    f"Expected: {expected}\n"
                    f"Actual: {actual}\n"
                    f"All intents: {intent_data.get('intents', [])}\n"
                    f"All skills: {[skill.name for skill in skills]}"
                )

        builder = prompt_module.PromptBuilder(
            router,
            max_characters=16000,
            token_limit=32000,
        )

        request = (
            "Debug this Python traceback and give me the complete corrected "
            "file at src/app.py.\n\n"
            "Command: python src/app.py\n"
            "Error: NameError: name 'undefined_name' is not defined\n\n"
            "```python\n"
            "print(undefined_name)\n"
            "```"
        )
        context = (
            "Platform: Windows 11\n"
            "Project root: D:\\Projects\\Offline-AI-Programmer"
        )

        report = builder.diagnostics(request, context)
        final_prompt = str(report.get("prompt") or "")

        if request not in final_prompt:
            fail("PromptBuilder did not preserve the exact user request")
        if "```python\nprint(undefined_name)\n```" not in final_prompt:
            fail("PromptBuilder did not preserve the supplied code block")
        if "src/app.py" not in final_prompt:
            fail("PromptBuilder did not preserve the supplied file path")
        if "python src/app.py" not in final_prompt:
            fail("PromptBuilder did not preserve the supplied command")
        if "NameError: name 'undefined_name' is not defined" not in final_prompt:
            fail("PromptBuilder did not preserve the supplied error")
        if "Offline AI Programmer" not in final_prompt:
            fail("PromptBuilder system identity is missing")
        if "intelligent offline writing assistant" in final_prompt.lower():
            fail("Obsolete writing-assistant system identity remains")
        if "# DEVELOPER OUTPUT CONTRACT" not in final_prompt:
            fail("Developer output contract is missing")
        if "# OPERATING RULES" not in final_prompt:
            fail("Developer operating rules are missing")
        if report.get("request_preserved") is not True:
            fail("Prompt diagnostics did not confirm request preservation")
        if report.get("persona") != "Senior Software Engineer":
            fail(
                "Unexpected prompt persona: "
                + repr(report.get("persona"))
            )
        if report.get("workflow") != "Debug Error":
            fail(
                "Unexpected prompt workflow: "
                + repr(report.get("workflow"))
            )
        if report.get("errors"):
            fail(
                "PromptBuilder diagnostics reported errors: "
                + repr(report.get("errors"))
            )
        if len(report.get("skills", [])) > 6:
            fail("PromptBuilder activated more than six skills")

        oversized_request = "A" * 17000
        oversized = builder.diagnostics(oversized_request)
        if oversized_request not in oversized["prompt"]:
            fail("Oversized user request was trimmed")
        if oversized.get("request_preserved") is not True:
            fail("Oversized request preservation was not reported")

        print(f"Routing cases       : {len(expectations)}")
        print("Request preservation: passed")
        print("Persona selection   : passed")
        print("Workflow selection  : passed")
        print("Developer contracts : passed")
    finally:
        restore_modules(previous)


def validate_installed_integration(
    module_root: Path,
    project_root: Path,
) -> None:
    loader_root = project_root / "loader"
    if not (
        (loader_root / "__init__.py").is_file()
        and (loader_root / "skill_registry.py").is_file()
    ):
        print("Project integration : skipped (standalone package)")
        return

    script = r'''
import json
import sys
from pathlib import Path

project_root = Path(sys.argv[1]).resolve()
module_root = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(project_root))

from loader.prompt_builder import PromptBuilder
from loader.skill_router import SkillRouter

router = SkillRouter().initialize(module_root)
assert len(router.registry) == 49, len(router.registry)

checks = {
    "Write a safe PowerShell script for Windows.": "PowerShell Developer",
    "Create a React component with loading and error states.": "React Developer",
    "Design a grounded RAG prompt with source citations.": "RAG Prompt Designer",
}
for prompt, expected in checks.items():
    names = router.names(prompt, limit=1)
    assert names and names[0] == expected, (prompt, names, expected)

request = """Debug this Python traceback and provide the complete corrected file.
```python
print(undefined_name)
```"""
builder = PromptBuilder(router)
report = builder.diagnostics(request, "File: app.py")
assert request in report["prompt"]
assert report["request_preserved"] is True
assert report["persona"] == "Senior Software Engineer"
assert report["workflow"] == "Debug Error"
assert not report["errors"], report["errors"]

print(json.dumps({
    "skills": len(router.registry),
    "persona": report["persona"],
    "workflow": report["workflow"],
    "request_preserved": report["request_preserved"],
}))
'''

    completed = subprocess.run(
        [
            sys.executable,
            "-c",
            script,
            str(project_root),
            str(module_root),
        ],
        cwd=str(project_root),
        capture_output=True,
        text=True,
        check=False,
    )

    if completed.returncode != 0:
        fail(
            "Installed loader integration failed.\n"
            f"STDOUT:\n{completed.stdout}\n"
            f"STDERR:\n{completed.stderr}"
        )

    lines = [
        line.strip()
        for line in completed.stdout.splitlines()
        if line.strip()
    ]
    if not lines:
        fail("Installed integration returned no result")

    try:
        result = json.loads(lines[-1])
    except json.JSONDecodeError as exc:
        fail(
            "Installed integration did not end with JSON: "
            f"{lines[-1]!r}: {exc}"
        )

    if result.get("skills") != EXPECTED_SKILLS:
        fail("Installed integration skill count is incorrect")
    if result.get("request_preserved") is not True:
        fail("Installed integration did not preserve the request")

    print("Project integration : passed")


def main() -> int:
    module_root = Path(__file__).resolve().parents[1]
    project_root = module_root.parents[1]
    loader_root = project_root / "loader"

    manifest = read_object(module_root / "manifest.json")
    if manifest.get("id") != "developer_assistant":
        fail("manifest id must be developer_assistant")
    if manifest.get("version") != "0.7.0":
        fail("manifest version must be 0.7.0")
    if manifest.get("phase") != 7:
        fail("manifest phase must be 7")
    if manifest.get("status") != "routing-and-prompt-builder-ready":
        fail("manifest Phase 7 status is incorrect")

    config = read_object(module_root / "routing_config.json")
    if config.get("version") != "0.7.0":
        fail("routing_config.json version must be 0.7.0")
    if not isinstance(config.get("intent_phrases"), dict):
        fail("routing_config.json must contain intent_phrases")

    updates = read_object(module_root / "loader_updates.json")
    entries = updates.get("files")
    if not isinstance(entries, list) or len(entries) != len(LOADER_FILES):
        fail("loader_updates.json does not list all Phase 7 loader files")

    for filename in LOADER_FILES:
        path = loader_root / filename
        if not path.is_file():
            fail(f"Missing Phase 7 loader file: {path}")
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            fail(f"Python syntax check failed for {path}: {exc}")

    validate_standalone(module_root, loader_root)
    validate_installed_integration(module_root, project_root)

    print(f"Loader files        : {len(LOADER_FILES)}")
    print(f"Active skills       : {EXPECTED_SKILLS}")
    print(f"Personas            : {EXPECTED_PERSONAS}")
    print(f"Advanced workflows  : {EXPECTED_ADVANCED_WORKFLOWS}")
    print("PHASE 7 VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PHASE 7 VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
