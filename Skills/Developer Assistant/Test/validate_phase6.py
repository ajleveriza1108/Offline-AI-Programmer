from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


EXPECTED_SKILL_COUNT = 49

EXPECTED_PERSONAS = {
    "Senior Software Engineer",
    "Python Developer",
    "Frontend Developer",
    "Full Stack Developer",
    "Security Engineer",
    "Quality Assurance Engineer",
    "Prompt Engineer",
    "Technical Writer",
    "Programming Tutor",
}

EXPECTED_WORKFLOWS = {
    "Build New Project",
    "Add New Feature",
    "Debug Error",
    "Review Existing Code",
    "Refactor Project",
    "Generate Tests",
    "Create System Prompt",
    "Improve Existing Prompt",
    "Release Project",
    "Cross Platform Readiness",
}

PERSONA_METADATA = {
    "name",
    "description",
    "version",
    "category",
    "priority",
    "enabled",
    "domains",
    "skills",
    "tags",
}


def fail(message: str) -> None:
    raise AssertionError(message)


def read_object(path: Path) -> dict[str, Any]:
    if not path.is_file():
        fail(f"Missing JSON file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in {path}: {exc}")
    if not isinstance(data, dict):
        fail(f"Expected a JSON object in {path}")
    return data


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(r"(?s)^\s*---\s*(.*?)\s*---(?:\s|$)", text)
    if not match:
        fail(f"Missing front matter: {path}")

    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip().lower()] = value.strip()
    return result


def split_values(value: str) -> set[str]:
    return {item.strip() for item in value.split(";") if item.strip()}


def main() -> int:
    module_root = Path(__file__).resolve().parents[1]
    project_root = module_root.parents[1]

    manifest = read_object(module_root / "manifest.json")
    if manifest.get("id") != "developer_assistant":
        fail("manifest id must be developer_assistant")
    if manifest.get("version") != "0.6.0":
        fail("manifest version must be 0.6.0")
    if manifest.get("phase") != 6:
        fail("manifest phase must be 6")
    if manifest.get("enabled") is not True or manifest.get("autoload") is not True:
        fail("module must be enabled and autoloaded")

    skills_registry = read_object(module_root / "skills.json")
    skill_entries = skills_registry.get("skills")
    if not isinstance(skill_entries, list):
        fail("skills.json must contain a skills list")
    if len(skill_entries) != EXPECTED_SKILL_COUNT:
        fail(
            f"Expected {EXPECTED_SKILL_COUNT} active skills, "
            f"found {len(skill_entries)}"
        )

    skill_names = {
        str(entry.get("name", "")).strip()
        for entry in skill_entries
        if isinstance(entry, dict)
    }
    if len(skill_names) != EXPECTED_SKILL_COUNT:
        fail("Skill names are missing or duplicated")

    for entry in skill_entries:
        if not isinstance(entry, dict):
            fail("Every skill entry must be an object")
        relative = str(entry.get("file") or entry.get("path") or "").strip()
        if not relative or not (module_root / relative).is_file():
            fail(f"Registered skill file is missing: {relative}")

    personas_registry = read_object(module_root / "personas.json")
    persona_entries = personas_registry.get("personas")
    if not isinstance(persona_entries, list):
        fail("personas.json must contain a personas list")
    if len(persona_entries) != len(EXPECTED_PERSONAS):
        fail(
            f"Expected {len(EXPECTED_PERSONAS)} personas, "
            f"found {len(persona_entries)}"
        )

    persona_names: set[str] = set()
    persona_paths: set[Path] = set()

    for entry in persona_entries:
        if not isinstance(entry, dict):
            fail("Every persona entry must be an object")

        name = str(entry.get("name", "")).strip()
        relative = str(entry.get("file", "")).strip()
        if not name or not relative:
            fail(f"Persona missing name or file: {entry}")

        path = (module_root / relative).resolve()
        if not path.is_file():
            fail(f"Persona file is missing: {relative}")
        if path in persona_paths:
            fail(f"Duplicate persona file: {relative}")
        persona_paths.add(path)

        metadata = parse_frontmatter(path)
        missing = sorted(PERSONA_METADATA - set(metadata))
        if missing:
            fail(f"{relative} missing metadata: {', '.join(missing)}")
        if metadata["name"] != name:
            fail(f"Persona name mismatch: {relative}")
        if metadata["enabled"].lower() != "true":
            fail(f"Persona is disabled: {name}")

        referenced_skills = split_values(metadata["skills"])
        unknown = referenced_skills - skill_names
        if unknown:
            fail(f"Persona {name} references unknown skills: {sorted(unknown)}")

        if set(entry.get("skills", [])) != referenced_skills:
            fail(f"Persona skill registry mismatch: {name}")

        persona_names.add(name)

    if persona_names != EXPECTED_PERSONAS:
        fail(
            "Persona names mismatch. Missing="
            + repr(sorted(EXPECTED_PERSONAS - persona_names))
            + " Extra="
            + repr(sorted(persona_names - EXPECTED_PERSONAS))
        )

    workflow_registry = read_object(module_root / "workflows.json")
    workflow_entries = workflow_registry.get("workflows")
    if not isinstance(workflow_entries, list):
        fail("workflows.json must contain a workflows list")
    if len(workflow_entries) != len(EXPECTED_WORKFLOWS):
        fail(
            f"Expected {len(EXPECTED_WORKFLOWS)} advanced workflows, "
            f"found {len(workflow_entries)}"
        )

    workflow_names: set[str] = set()
    for entry in workflow_entries:
        if not isinstance(entry, dict):
            fail("Every workflow entry must be an object")

        name = str(entry.get("name", "")).strip()
        relative = str(entry.get("file", "")).strip()
        if not name or not relative:
            fail(f"Workflow missing name or file: {entry}")

        if not (module_root / relative).is_file():
            fail(f"Workflow file is missing: {relative}")

        unknown_skills = set(entry.get("skills", [])) - skill_names
        if unknown_skills:
            fail(f"Workflow {name} references unknown skills: {sorted(unknown_skills)}")

        unknown_personas = set(entry.get("personas", [])) - EXPECTED_PERSONAS
        if unknown_personas:
            fail(
                f"Workflow {name} references unknown personas: "
                f"{sorted(unknown_personas)}"
            )

        workflow_names.add(name)

    if workflow_names != EXPECTED_WORKFLOWS:
        fail(
            "Workflow names mismatch. Missing="
            + repr(sorted(EXPECTED_WORKFLOWS - workflow_names))
            + " Extra="
            + repr(sorted(workflow_names - EXPECTED_WORKFLOWS))
        )

    catalog = read_object(module_root / "resource_catalog.json")
    counts = catalog.get("counts")
    if not isinstance(counts, dict):
        fail("resource_catalog.json must contain counts")
    if counts.get("skills") != EXPECTED_SKILL_COUNT:
        fail("Resource catalog skill count is incorrect")
    if counts.get("personas") != len(EXPECTED_PERSONAS):
        fail("Resource catalog persona count is incorrect")
    if counts.get("advanced_workflows") != len(EXPECTED_WORKFLOWS):
        fail("Resource catalog workflow count is incorrect")

    knowledge_markdown = list((module_root / "Knowledge").rglob("*.md"))
    if knowledge_markdown:
        fail(
            "Knowledge contains Markdown files that the current loader would "
            "register as skills: "
            + ", ".join(str(path.relative_to(module_root)) for path in knowledge_markdown)
        )

    if (project_root / "loader").is_dir():
        sys.path.insert(0, str(project_root))

        from loader.manifest_loader import ManifestLoader
        from loader.module_loader import ModuleLoader
        from loader.skill_registry import SkillRegistry

        diagnostics = ManifestLoader().diagnostics(module_root)
        if not diagnostics.get("valid"):
            fail("ManifestLoader rejected the module: " + repr(diagnostics))

        modules = ModuleLoader().discover(project_root / "Skills")
        if "developer_assistant" not in modules:
            fail("ModuleLoader did not discover developer_assistant")

        actual = SkillRegistry()
        actual.discover(module_root)
        actual_names = set(actual.names())
        if actual_names != skill_names:
            fail(
                "Actual SkillRegistry mismatch. Missing="
                + repr(sorted(skill_names - actual_names))
                + " Extra="
                + repr(sorted(actual_names - skill_names))
            )

        print("ManifestLoader : passed")
        print("ModuleLoader   : passed")
        print(f"SkillRegistry  : passed ({len(actual_names)} skills)")
    else:
        print("Loader checks  : skipped (package is not installed in the project)")

    print(f"Active skills      : {len(skill_names)}")
    print(f"Personas           : {len(persona_names)}")
    print(f"Advanced workflows : {len(workflow_names)}")
    print("PHASE 6 VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PHASE 6 VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
