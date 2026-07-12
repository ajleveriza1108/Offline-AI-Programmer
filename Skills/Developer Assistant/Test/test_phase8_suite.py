from __future__ import annotations

import compileall
import contextlib
import io
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from phase8_testlib import (
    dependency_cycles,
    installed_project_available,
    load_environment,
    parse_frontmatter,
    project_root,
    read_json,
)


MODULE_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = project_root(MODULE_ROOT)
LOADER_ROOT = PROJECT_ROOT / "loader"

EXPECTED_SKILLS = 49
EXPECTED_PERSONAS = 9
EXPECTED_WORKFLOWS = 10
LOADER_FILES = (
    "intent_classifier.py",
    "skill_ranker.py",
    "skill_router.py",
    "persona_loader.py",
    "workflow_loader.py",
    "prompt_builder.py",
)


class RegistryIntegrityTests(unittest.TestCase):
    def test_manifest(self) -> None:
        manifest = read_json(MODULE_ROOT / "manifest.json")
        self.assertEqual(manifest.get("id"), "developer_assistant")
        self.assertEqual(manifest.get("version"), "0.8.0")
        self.assertEqual(manifest.get("phase"), 8)
        self.assertEqual(manifest.get("status"), "complete-regression-ready")
        self.assertIs(manifest.get("enabled"), True)
        self.assertIs(manifest.get("autoload"), True)

    def test_skill_registry_and_frontmatter(self) -> None:
        entries = read_json(MODULE_ROOT / "skills.json").get("skills")
        self.assertIsInstance(entries, list)
        self.assertEqual(len(entries), EXPECTED_SKILLS)

        names: set[str] = set()
        paths: set[Path] = set()

        for entry in entries:
            self.assertIsInstance(entry, dict)
            name = str(entry.get("name") or "").strip()
            relative = str(entry.get("file") or entry.get("path") or "").strip()
            self.assertTrue(name)
            self.assertTrue(relative)

            path = (MODULE_ROOT / relative).resolve()
            self.assertTrue(path.is_file(), relative)
            self.assertNotIn(path, paths, relative)
            self.assertNotIn(name.lower(), names, name)

            metadata = parse_frontmatter(path)
            for field in (
                "name",
                "description",
                "category",
                "priority",
                "enabled",
                "actions",
                "tags",
                "dependencies",
            ):
                self.assertIn(field, metadata, f"{relative}: {field}")
            self.assertEqual(metadata["name"], name)
            self.assertEqual(metadata["enabled"].lower(), "true")

            paths.add(path)
            names.add(name.lower())

    def test_dependencies_exist_and_are_acyclic(self) -> None:
        skill_names = {
            str(entry.get("name") or "")
            for entry in read_json(MODULE_ROOT / "skills.json").get("skills", [])
        }
        dependencies = read_json(MODULE_ROOT / "dependencies.json")
        normalized: dict[str, list[str]] = {}

        for source, targets in dependencies.items():
            self.assertIn(source, skill_names)
            self.assertIsInstance(targets, list)
            normalized[source] = []
            for target in targets:
                self.assertIn(target, skill_names, f"{source} -> {target}")
                normalized[source].append(target)

        self.assertEqual(dependency_cycles(normalized), [])

    def test_persona_registry(self) -> None:
        skills = {
            str(entry.get("name") or "")
            for entry in read_json(MODULE_ROOT / "skills.json").get("skills", [])
        }
        personas = read_json(MODULE_ROOT / "personas.json").get("personas")
        self.assertIsInstance(personas, list)
        self.assertEqual(len(personas), EXPECTED_PERSONAS)

        names = set()
        for entry in personas:
            name = str(entry.get("name") or "")
            relative = str(entry.get("file") or "")
            self.assertTrue(name)
            self.assertTrue((MODULE_ROOT / relative).is_file())
            self.assertNotIn(name, names)
            self.assertFalse(set(entry.get("skills", [])) - skills)
            names.add(name)

    def test_workflow_registry(self) -> None:
        skills = {
            str(entry.get("name") or "")
            for entry in read_json(MODULE_ROOT / "skills.json").get("skills", [])
        }
        personas = {
            str(entry.get("name") or "")
            for entry in read_json(MODULE_ROOT / "personas.json").get("personas", [])
        }
        workflows = read_json(MODULE_ROOT / "workflows.json").get("workflows")
        self.assertIsInstance(workflows, list)
        self.assertEqual(len(workflows), EXPECTED_WORKFLOWS)

        names = set()
        for entry in workflows:
            name = str(entry.get("name") or "")
            relative = str(entry.get("file") or "")
            self.assertTrue(name)
            self.assertTrue((MODULE_ROOT / relative).is_file())
            self.assertNotIn(name, names)
            self.assertFalse(set(entry.get("skills", [])) - skills)
            self.assertFalse(set(entry.get("personas", [])) - personas)
            names.add(name)

    def test_knowledge_markdown_is_not_misregistered(self) -> None:
        self.assertEqual(list((MODULE_ROOT / "Knowledge").rglob("*.md")), [])

    def test_all_json_resources_parse(self) -> None:
        for path in sorted(MODULE_ROOT.rglob("*.json")):
            with self.subTest(path=path.relative_to(MODULE_ROOT)):
                json.loads(path.read_text(encoding="utf-8-sig"))


class LoaderContractTests(unittest.TestCase):
    def test_loader_files_compile(self) -> None:
        for filename in LOADER_FILES:
            path = LOADER_ROOT / filename
            self.assertTrue(path.is_file(), filename)
            py_compile.compile(str(path), doraise=True)

    def test_loader_public_methods(self) -> None:
        with load_environment(MODULE_ROOT) as env:
            for method in ("score", "classify", "extract", "primary", "detect", "diagnostics"):
                self.assertTrue(callable(getattr(env.classifier, method, None)), method)
            for method in ("rank", "top", "rerank", "sort"):
                self.assertTrue(callable(getattr(env.ranker, method, None)), method)
            for method in ("build", "preview", "diagnostics", "clear"):
                self.assertTrue(callable(getattr(env.builder, method, None)), method)
            for resource in (env.personas, env.workflows):
                for method in ("discover", "select", "get", "names", "diagnostics"):
                    self.assertTrue(callable(getattr(resource, method, None)), method)

    def test_no_legacy_writing_router_terms(self) -> None:
        forbidden = (
            "writing_orchestrator",
            "intelligent offline writing assistant",
            "business writer.skill",
            "content planner.skill",
        )
        combined = "\n".join(
            (LOADER_ROOT / filename).read_text(
                encoding="utf-8-sig", errors="replace"
            ).lower()
            for filename in LOADER_FILES
        )
        for term in forbidden:
            self.assertNotIn(term, combined)

    def test_loader_avoids_high_risk_execution_constructs(self) -> None:
        forbidden_patterns = (
            r"\beval\s*\(",
            r"\bexec\s*\(",
            r"shell\s*=\s*true",
            r"pickle\.loads\s*\(",
            r"invoke-expression",
        )
        combined = "\n".join(
            (LOADER_ROOT / filename).read_text(
                encoding="utf-8-sig", errors="replace"
            ).lower()
            for filename in LOADER_FILES
        )
        for pattern in forbidden_patterns:
            self.assertIsNone(re.search(pattern, combined), pattern)


class RoutingRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context = load_environment(MODULE_ROOT)
        cls.env = cls.context.__enter__()
        cls.cases = json.loads(
            (MODULE_ROOT / "Test" / "phase8_regression_cases.json").read_text(
                encoding="utf-8-sig"
            )
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.context.__exit__(None, None, None)

    def test_all_routing_cases(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["id"]):
                prompt = case["prompt"]
                intent_data = self.env.classifier.extract(prompt)
                skills = self.env.router.route(prompt, limit=6)
                skill_names = [skill.name for skill in skills]
                persona = self.env.personas.select(
                    prompt,
                    intent_data.get("intents", []),
                    skills,
                )
                workflow = self.env.workflows.select(
                    prompt,
                    intent_data.get("intents", []),
                    skills,
                    persona,
                )

                self.assertEqual(
                    intent_data.get("primary"),
                    case["expected_primary_intent"],
                )

                if not case.get("allow_fallback"):
                    self.assertTrue(skill_names)
                    self.assertEqual(
                        skill_names[0],
                        case["expected_primary_skill"],
                    )

                for required in case.get("required_skills", []):
                    self.assertIn(required, skill_names)

                for forbidden in case.get("forbidden_skills", []):
                    self.assertNotIn(forbidden, skill_names)

                self.assertEqual(
                    persona.name if persona else None,
                    case.get("expected_persona"),
                )
                self.assertEqual(
                    workflow.name if workflow else None,
                    case.get("expected_workflow"),
                )

    def test_routing_is_deterministic(self) -> None:
        prompt = "Create a React component with correct hooks and loading states."
        first = self.env.router.names(prompt, limit=6)
        for _ in range(10):
            self.assertEqual(self.env.router.names(prompt, limit=6), first)

    def test_direct_routing_remains_focused(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["id"]):
                selected = self.env.router.route(case["prompt"], limit=10)
                self.assertLessEqual(len(selected), 4)


class PromptBuilderRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context = load_environment(MODULE_ROOT)
        cls.env = cls.context.__enter__()
        cls.cases = json.loads(
            (
                MODULE_ROOT
                / "Test"
                / "phase8_prompt_preservation_cases.json"
            ).read_text(encoding="utf-8-sig")
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.context.__exit__(None, None, None)

    def test_exact_request_preservation(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["id"]):
                request = case["request"]
                report = self.env.builder.diagnostics(
                    request,
                    "Platform: Windows 11\nProject: Offline AI Programmer",
                )
                prompt = report["prompt"]
                self.assertIn(request, prompt)
                self.assertIs(report.get("request_preserved"), True)
                for required in case.get("required_substrings", []):
                    self.assertIn(required, prompt)

    def test_developer_contracts_and_identity(self) -> None:
        request = "Debug this Python traceback and provide the complete corrected file."
        report = self.env.builder.diagnostics(request, "File: app.py")
        prompt = report["prompt"]

        self.assertIn("Offline AI Programmer", prompt)
        self.assertIn("# DEVELOPER OUTPUT CONTRACT", prompt)
        self.assertIn("# OPERATING RULES", prompt)
        self.assertNotIn("intelligent offline writing assistant", prompt.lower())
        self.assertLessEqual(len(report.get("skills", [])), 6)
        self.assertEqual(report.get("workflow"), "Debug Error")
        self.assertEqual(report.get("persona"), "Senior Software Engineer")
        self.assertEqual(report.get("errors"), [])

    def test_oversized_request_is_not_trimmed(self) -> None:
        builder_class = self.env.modules["prompt_builder"].PromptBuilder
        builder = builder_class(
            self.env.router,
            max_characters=4000,
            token_limit=8000,
        )
        request = "BEGIN-" + ("A" * 12000) + "-END"
        report = builder.diagnostics(request)
        self.assertIn(request, report["prompt"])
        self.assertIs(report.get("request_preserved"), True)
        self.assertIs(report.get("over_character_limit"), True)

    def test_builder_does_not_write_to_stdout(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.env.builder.build("Create a safe PowerShell script.")
        self.assertEqual(buffer.getvalue(), "")


class InstallerSafetyTests(unittest.TestCase):
    def test_installers_have_backup_restore_and_validation(self) -> None:
        ps1 = (PROJECT_ROOT / "install_phase8.ps1").read_text(
            encoding="utf-8-sig", errors="replace"
        )
        sh = (PROJECT_ROOT / "install_phase8.sh").read_text(
            encoding="utf-8-sig", errors="replace"
        )

        for text in (ps1, sh):
            lowered = text.lower()
            self.assertIn(".phase-backups", lowered)
            self.assertIn("validate_phase8.py", lowered)
            self.assertIn("prompt_builder.py", lowered)
            self.assertIn("skill_router.py", lowered)

        self.assertIn("Restore-Phase8Backup", ps1)
        self.assertIn("restore_phase8_backup", sh)

    def test_shell_installer_syntax_when_bash_is_available(self) -> None:
        if os.name == "nt":
            self.skipTest(
                "Bash syntax is validated on Linux or macOS; "
                "Windows bash.exe launches WSL and cannot consume the native "
                "Windows path used by this test."
            )

        bash = shutil.which("bash")
        if not bash:
            self.skipTest("bash is not installed")
        completed = subprocess.run(
            [bash, "-n", str(PROJECT_ROOT / "install_phase8.sh")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)


class InstalledProjectIntegrationTests(unittest.TestCase):
    def test_actual_project_loader_integration(self) -> None:
        if not installed_project_available(MODULE_ROOT):
            self.skipTest("Package is not installed inside the full project")

        script = r"""
import json
import sys
from pathlib import Path

project_root = Path(sys.argv[1]).resolve()
module_root = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(project_root))

from loader.prompt_builder import PromptBuilder
from loader.skill_router import SkillRouter

router = SkillRouter().initialize(module_root)
assert len(router.registry) == 49

checks = {
    "Write a safe PowerShell script for Windows.": "PowerShell Developer",
    "Create a React component with loading and error states.": "React Developer",
    "Design a grounded RAG prompt with source citations.": "RAG Prompt Designer",
    "Create tests for the API and database.": "Test Generator",
}
for prompt, expected in checks.items():
    names = router.names(prompt, limit=1)
    assert names and names[0] == expected, (prompt, names, expected)

request = (
    "Debug this Python traceback and provide the complete corrected file.\n"
    "```python\n"
    "print(undefined_name)\n"
    "```"
)
builder = PromptBuilder(router)
report = builder.diagnostics(request, "File: app.py")
assert request in report["prompt"]
assert report["request_preserved"] is True
assert report["workflow"] == "Debug Error"
assert not report["errors"], report["errors"]

print(json.dumps({
    "skills": len(router.registry),
    "request_preserved": report["request_preserved"],
    "workflow": report["workflow"],
}))
"""

        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                str(PROJECT_ROOT),
                str(MODULE_ROOT),
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"STDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}",
        )
        lines = [line for line in completed.stdout.splitlines() if line.strip()]
        self.assertTrue(lines)
        result = json.loads(lines[-1])
        self.assertEqual(result.get("skills"), EXPECTED_SKILLS)
        self.assertIs(result.get("request_preserved"), True)

    def test_project_python_compiles(self) -> None:
        if not installed_project_available(MODULE_ROOT):
            self.skipTest("Package is not installed inside the full project")
        self.assertTrue(
            compileall.compile_dir(
                str(PROJECT_ROOT / "loader"),
                quiet=1,
                force=True,
            )
        )

    def test_node_server_syntax_in_full_mode(self) -> None:
        if os.environ.get("PHASE8_FULL") != "1":
            self.skipTest("Use --full to run optional Node.js checks")
        server = PROJECT_ROOT / "scripts" / "server" / "serve.cjs"
        if not server.is_file():
            self.skipTest("scripts/server/serve.cjs is not present")
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed")

        completed = subprocess.run(
            [node, "--check", str(server)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_frontend_build_in_full_mode_when_dependencies_exist(self) -> None:
        if os.environ.get("PHASE8_FULL") != "1":
            self.skipTest("Use --full to run optional frontend build checks")

        frontend = PROJECT_ROOT / "app" / "frontend"
        package_json = frontend / "package.json"
        node_modules = frontend / "node_modules"
        npm = shutil.which("npm")

        if not package_json.is_file():
            self.skipTest("Frontend package.json is not present")
        if not node_modules.is_dir():
            self.skipTest("Frontend dependencies are not installed")
        if not npm:
            self.skipTest("npm is not installed")

        completed = subprocess.run(
            [npm, "run", "build"],
            cwd=str(frontend),
            capture_output=True,
            text=True,
            check=False,
            timeout=180,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"STDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

