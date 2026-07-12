from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


SHARED_SKILLS = {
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

PROGRAMMING_SKILLS = {
    "Code Generator",
    "Code Explainer",
    "Debugger",
    "Error Log Analyzer",
    "Code Reviewer",
    "Code Refactorer",
    "Test Generator",
    "Python Developer",
    "JavaScript Developer",
    "PowerShell Developer",
    "Git and GitHub Assistant",
}

EXPECTED_SKILLS = SHARED_SKILLS | PROGRAMMING_SKILLS

REQUIRED_METADATA = {
    "name",
    "description",
    "category",
    "priority",
    "enabled",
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


def discover_like_loader(module_root: Path) -> dict[str, Path]:
    discovered: dict[str, Path] = {}
    for folder_name in ("Skills", "Knowledge"):
        folder = module_root / folder_name
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*.md")):
            metadata = parse_frontmatter(path)
            name = metadata.get("name", path.stem.replace(".skill", ""))
            discovered[name] = path
    return discovered


def assert_no_dependency_cycles(dependencies: dict[str, list[str]]) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(name: str, trail: list[str]) -> None:
        if name in visited:
            return
        if name in visiting:
            fail("Dependency cycle: " + " -> ".join(trail + [name]))

        visiting.add(name)
        for target in dependencies.get(name, []):
            visit(target, trail + [name])
        visiting.remove(name)
        visited.add(name)

    for skill_name in EXPECTED_SKILLS:
        visit(skill_name, [])


def main() -> int:
    module_root = Path(__file__).resolve().parents[1]
    project_root = module_root.parents[1]

    manifest = read_object(module_root / "manifest.json")
    if manifest.get("id") != "developer_assistant":
        fail("manifest id must be developer_assistant")
    if manifest.get("version") != "0.3.0":
        fail("manifest version must be 0.3.0")
    if manifest.get("phase") != 3:
        fail("manifest phase must be 3")
    if manifest.get("enabled") is not True or manifest.get("autoload") is not True:
        fail("module must be enabled and autoloaded")

    registry = read_object(module_root / "skills.json")
    entries = registry.get("skills")
    if not isinstance(entries, list):
        fail("skills.json must contain a skills list")
    if len(entries) != len(EXPECTED_SKILLS):
        fail(f"Expected {len(EXPECTED_SKILLS)} registry entries, found {len(entries)}")

    names: set[str] = set()
    paths: set[Path] = set()

    for entry in entries:
        if not isinstance(entry, dict):
            fail("Every skill entry must be an object")

        name = str(entry.get("name", "")).strip()
        relative = str(entry.get("file") or entry.get("path") or "").strip()
        if not name or not relative:
            fail(f"Skill entry missing name or file: {entry}")

        path = (module_root / relative).resolve()
        if not path.is_file():
            fail(f"Configured skill file does not exist: {relative}")
        if path in paths:
            fail(f"Duplicate skill path: {relative}")
        paths.add(path)

        metadata = parse_frontmatter(path)
        missing = sorted(REQUIRED_METADATA - set(metadata))
        if missing:
            fail(f"{relative} missing metadata: {', '.join(missing)}")
        if metadata["name"] != name:
            fail(f"Name mismatch: {relative}")
        if metadata["enabled"].lower() != "true":
            fail(f"Skill is disabled: {name}")
        if not metadata["description"]:
            fail(f"Skill has no description: {name}")
        if not metadata["actions"]:
            fail(f"Skill has no actions: {name}")
        if not metadata["tags"]:
            fail(f"Skill has no tags: {name}")

        names.add(name)

    if names != EXPECTED_SKILLS:
        fail(
            "Registry names mismatch. Missing="
            + repr(sorted(EXPECTED_SKILLS - names))
            + " Extra="
            + repr(sorted(names - EXPECTED_SKILLS))
        )

    dependencies = read_object(module_root / "dependencies.json")
    normalized_dependencies: dict[str, list[str]] = {}

    for source, targets in dependencies.items():
        if source not in EXPECTED_SKILLS:
            fail(f"Unknown dependency source: {source}")
        if not isinstance(targets, list):
            fail(f"Dependencies for {source} must be a list")
        normalized_dependencies[source] = []
        for target in targets:
            if target not in EXPECTED_SKILLS:
                fail(f"Unknown dependency target: {source} -> {target}")
            normalized_dependencies[source].append(target)

    assert_no_dependency_cycles(normalized_dependencies)

    # Reproduce the actual loader's broad Markdown discovery behavior.
    discovered = discover_like_loader(module_root)
    if set(discovered) != EXPECTED_SKILLS:
        fail(
            "Loader-style discovery mismatch. Unexpected Markdown resources may "
            "have been registered. Missing="
            + repr(sorted(EXPECTED_SKILLS - set(discovered)))
            + " Extra="
            + repr(sorted(set(discovered) - EXPECTED_SKILLS))
        )

    knowledge_markdown = list((module_root / "Knowledge").rglob("*.md"))
    if knowledge_markdown:
        fail(
            "Knowledge contains Markdown files that the current loader would "
            "register as skills: "
            + ", ".join(str(path.relative_to(module_root)) for path in knowledge_markdown)
        )

    prompts = json.loads(
        (module_root / "Test" / "phase3_prompts.json").read_text(encoding="utf-8-sig")
    )
    prompt_targets = {str(item.get("expected", "")) for item in prompts}
    if prompt_targets != PROGRAMMING_SKILLS:
        fail("Phase 3 prompts must cover all programming skills exactly")

    # Exercise the actual loader when installed in the project.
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

        if actual_names != EXPECTED_SKILLS:
            fail(
                "Actual SkillRegistry mismatch. Missing="
                + repr(sorted(EXPECTED_SKILLS - actual_names))
                + " Extra="
                + repr(sorted(actual_names - EXPECTED_SKILLS))
            )

        for source, targets in normalized_dependencies.items():
            metadata = actual.get(source)
            if metadata is None:
                fail(f"Actual registry cannot retrieve {source}")
            actual_targets = set(metadata.dependencies)
            for target in targets:
                if target.lower() not in actual_targets:
                    fail(f"Actual dependency missing: {source} -> {target}")

        print("ManifestLoader : passed")
        print("ModuleLoader   : passed")
        print(f"SkillRegistry  : passed ({len(actual_names)} skills)")
    else:
        print("Loader checks  : skipped (package is not installed in the project)")

    print(f"Shared skills     : {len(SHARED_SKILLS)}")
    print(f"Programming skills: {len(PROGRAMMING_SKILLS)}")
    print(f"Total skills      : {len(EXPECTED_SKILLS)}")
    print("PHASE 3 VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PHASE 3 VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
