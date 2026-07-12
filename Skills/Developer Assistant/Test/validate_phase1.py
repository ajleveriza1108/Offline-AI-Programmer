from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


REQUIRED_MANIFEST_FIELDS = {
    "id",
    "name",
    "version",
    "enabled",
    "autoload",
}

EXPECTED_DIRECTORIES = {
    "Skills",
    "Skills/Shared",
    "Skills/Programming",
    "Skills/Web Development",
    "Skills/Prompt Engineering",
    "Personas",
    "Knowledge",
    "Templates",
    "Workflows",
    "Quality Rules",
    "Output Formats",
    "Examples",
    "Test",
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


def main() -> int:
    module_root = Path(__file__).resolve().parents[1]
    project_root = module_root.parents[1]

    print(f"Module root : {module_root}")
    print(f"Project root: {project_root}")

    manifest = read_object(module_root / "manifest.json")
    missing_fields = sorted(REQUIRED_MANIFEST_FIELDS - set(manifest))
    if missing_fields:
        fail("Manifest missing required fields: " + ", ".join(missing_fields))

    if manifest["id"] != "developer_assistant":
        fail("Manifest id must be 'developer_assistant'.")
    if manifest["name"] != "Developer Assistant":
        fail("Manifest name must be 'Developer Assistant'.")
    if manifest["enabled"] is not True:
        fail("Developer Assistant must be enabled.")
    if manifest["autoload"] is not True:
        fail("Developer Assistant must autoload.")

    for relative in manifest.get("required_files", []):
        path = module_root / str(relative)
        if not path.exists():
            fail(f"Manifest required file or directory is missing: {relative}")

    for relative in sorted(EXPECTED_DIRECTORIES):
        path = module_root / relative
        if not path.is_dir():
            fail(f"Expected directory is missing: {relative}")

    skills = read_object(module_root / "skills.json")
    if not isinstance(skills.get("skills"), list):
        fail("skills.json must contain a 'skills' list.")

    dependencies = read_object(module_root / "dependencies.json")

    configured_files: list[str] = []
    for entry in skills["skills"]:
        if not isinstance(entry, dict):
            fail("Every skills.json entry must be an object.")
        relative = entry.get("file") or entry.get("path")
        if relative:
            configured_files.append(str(relative))
            if not (module_root / str(relative)).is_file():
                fail(f"Configured skill file does not exist: {relative}")

    print(f"Configured skills: {len(skills['skills'])}")
    print(f"Dependencies     : {len(dependencies)}")

    # Run the project's real loader checks when this package is installed in
    # the Offline AI Programmer repository.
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
            fail("ModuleLoader did not discover 'developer_assistant'.")

        registry = SkillRegistry()
        registry.discover(module_root)
        stats = registry.statistics()
        if stats.get("errors", 0):
            fail("SkillRegistry reported errors: " + repr(registry.errors))

        print("ManifestLoader  : passed")
        print("ModuleLoader    : passed")
        print(f"SkillRegistry   : passed ({stats.get('skills', 0)} skills)")
    else:
        print("Loader checks   : skipped (package is not inside the project yet)")

    print("PHASE 1 VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"PHASE 1 VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
