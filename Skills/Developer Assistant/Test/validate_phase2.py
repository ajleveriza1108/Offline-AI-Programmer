from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


EXPECTED_SKILLS = {
    "Requirement Analyst",
    "Technical Planner",
    "Solution Architect",
    "File Structure Planner",
    "Dependency Analyst",
    "Compatibility Reviewer",
    "Documentation Generator",
    "Quality Reviewer",
    "Revision Manager",
}

REQUIRED_METADATA = {
    "name",
    "description",
    "category",
    "priority",
    "enabled",
    "aliases",
    "actions",
    "tags",
    "dependencies",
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


def frontmatter(path: Path) -> dict[str, str]:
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


def main() -> int:
    module_root = Path(__file__).resolve().parents[1]
    project_root = module_root.parents[1]

    manifest = read_object(module_root / "manifest.json")
    if manifest.get("id") != "developer_assistant":
        fail("manifest.json id must be developer_assistant")
    if manifest.get("version") != "0.2.0":
        fail("manifest.json version must be 0.2.0")
    if manifest.get("phase") != 2:
        fail("manifest.json phase must be 2")
    if manifest.get("enabled") is not True or manifest.get("autoload") is not True:
        fail("Developer Assistant must be enabled and autoloaded")

    registry = read_object(module_root / "skills.json")
    entries = registry.get("skills")
    if not isinstance(entries, list):
        fail("skills.json must contain a skills list")
    if len(entries) != len(EXPECTED_SKILLS):
        fail(f"Expected {len(EXPECTED_SKILLS)} skills, found {len(entries)}")

    names: set[str] = set()
    paths: set[Path] = set()

    for entry in entries:
        if not isinstance(entry, dict):
            fail("Every skill registry entry must be an object")
        name = str(entry.get("name", "")).strip()
        relative = str(entry.get("file") or entry.get("path") or "").strip()
        if not name or not relative:
            fail(f"Skill entry missing name or file: {entry}")

        path = (module_root / relative).resolve()
        if not path.is_file():
            fail(f"Configured skill file is missing: {relative}")
        if path in paths:
            fail(f"Duplicate skill path: {relative}")
        paths.add(path)

        metadata = frontmatter(path)
        missing = sorted(REQUIRED_METADATA - set(metadata))
        if missing:
            fail(f"{relative} missing metadata fields: {', '.join(missing)}")
        if metadata["name"] != name:
            fail(f"Name mismatch for {relative}: {metadata['name']} != {name}")
        if metadata["enabled"].lower() != "true":
            fail(f"Skill must be enabled: {name}")
        if not metadata["actions"]:
            fail(f"Skill has no actions: {name}")
        if not metadata["tags"]:
            fail(f"Skill has no tags: {name}")
        names.add(name)

    if names != EXPECTED_SKILLS:
        fail(
            "Unexpected skill names. Missing="
            + repr(sorted(EXPECTED_SKILLS - names))
            + " Extra="
            + repr(sorted(names - EXPECTED_SKILLS))
        )

    dependencies = read_object(module_root / "dependencies.json")
    for source, targets in dependencies.items():
        if source not in names:
            fail(f"Dependency source is not a registered skill: {source}")
        if not isinstance(targets, list):
            fail(f"Dependencies for {source} must be a list")
        for target in targets:
            if target not in names:
                fail(f"Missing dependency target: {source} -> {target}")

    prompts_path = module_root / "Test" / "phase2_prompts.json"
    prompts = json.loads(prompts_path.read_text(encoding="utf-8-sig"))
    if len(prompts) != len(EXPECTED_SKILLS):
        fail("phase2_prompts.json must cover every Phase 2 skill")
    prompt_targets = {str(item.get("expected", "")) for item in prompts}
    if prompt_targets != EXPECTED_SKILLS:
        fail("Routing test prompts do not cover every expected skill")

    # Exercise the project's actual loader when installed in the repository.
    loader_root = project_root / "loader"
    if loader_root.is_dir():
        sys.path.insert(0, str(project_root))

        from loader.manifest_loader import ManifestLoader
        from loader.module_loader import ModuleLoader
        from loader.skill_registry import SkillRegistry

        manifest_loader = ManifestLoader()
        diagnostics = manifest_loader.diagnostics(module_root)
        if not diagnostics.get("valid"):
            fail("ManifestLoader rejected the module: " + repr(diagnostics))

        discovered = ModuleLoader().discover(project_root / "Skills")
        if "developer_assistant" not in discovered:
            fail("ModuleLoader did not discover developer_assistant")

        skill_registry = SkillRegistry()
        skill_registry.discover(module_root)
        stats = skill_registry.statistics()

        if stats.get("errors", 0):
            fail("SkillRegistry reported errors: " + repr(skill_registry.errors))
        if stats.get("skills") != len(EXPECTED_SKILLS):
            fail(f"SkillRegistry found {stats.get('skills')} skills, expected {len(EXPECTED_SKILLS)}")
        if set(skill_registry.names()) != EXPECTED_SKILLS:
            fail("SkillRegistry names do not match the expected skills")

        for source, targets in dependencies.items():
            skill = skill_registry.get(source)
            if skill is None:
                fail(f"SkillRegistry cannot retrieve {source}")
            for target in targets:
                if target.lower() not in set(skill.dependencies):
                    fail(f"Dependency was not applied: {source} -> {target}")

        print("ManifestLoader : passed")
        print("ModuleLoader   : passed")
        print(f"SkillRegistry  : passed ({stats.get('skills')} skills)")
    else:
        print("Loader checks  : skipped (package is not installed in the project)")

    print(f"Registered skills: {len(EXPECTED_SKILLS)}")
    print(f"Dependencies     : {sum(len(value) for value in dependencies.values())}")
    print("PHASE 2 VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PHASE 2 VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
