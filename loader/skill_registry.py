from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

@dataclass
class SkillMetadata:
    name: str
    path: Path
    category: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    priority: int = 50
    enabled: bool = True
    dependencies: List[str] = field(default_factory=list)
    description: str = ""
    score: float = 0.0
    aliases: List[str] = field(default_factory=list)
    source: str = "filesystem"
    metadata: Dict[str, Any] = field(default_factory=dict, repr=False)

class SkillRegistry:
    """Discovers and indexes module skills from the filesystem."""

    METADATA_KEYS = {
        "name", "description", "category", "categories", "priority",
        "enabled", "tags", "actions", "dependencies", "aliases",
        "version", "author",
    }
    PRIORITY_NAMES = {
        "lowest": 10, "low": 25, "normal": 50, "medium": 50,
        "high": 80, "highest": 100, "critical": 100,
    }

    def __init__(self) -> None:
        self.skills: Dict[str, SkillMetadata] = {}
        self.aliases: Dict[str, str] = {}
        self.by_category: Dict[str, List[SkillMetadata]] = {}
        self.by_action: Dict[str, List[SkillMetadata]] = {}
        self.by_tag: Dict[str, List[SkillMetadata]] = {}
        self.module_path: Optional[Path] = None
        self.discovered_files: List[Path] = []
        self.duplicates: List[Dict[str, str]] = []
        self.errors: List[Dict[str, str]] = []

    def _log(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    @staticmethod
    def _key(value: Any) -> str:
        text = str(value or "").strip().replace("\\", "/").rsplit("/", 1)[-1]
        text = re.sub(r"(?i)\.skill\.md$|\.md$", "", text)
        return re.sub(r"\s+", " ", re.sub(r"[_\-]+", " ", text)).strip().lower()

    @classmethod
    def _display_name(cls, path: Path) -> str:
        return re.sub(r"[_\-]+", " ", re.sub(
            r"(?i)\.skill\.md$|\.md$", "", path.name
        )).strip()

    @staticmethod
    def _unique(values: Iterable[str]) -> List[str]:
        result, seen = [], set()
        for value in values:
            item = str(value).strip().lower()
            if item and item not in seen:
                seen.add(item)
                result.append(item)
        return result

    def clear(self) -> None:
        self.skills.clear()
        self.aliases.clear()
        self.by_category.clear()
        self.by_action.clear()
        self.by_tag.clear()
        self.discovered_files.clear()
        self.duplicates.clear()
        self.errors.clear()

    def _error(self, stage: str, path: Path, error: Any) -> None:
        self.errors.append({"stage": stage, "path": str(path), "error": str(error)})
        self._log(f"[SkillRegistry:{stage}] {path}: {error}")

    @staticmethod
    def _read_json(path: Path) -> Dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def _json_or_empty(self, path: Path, stage: str) -> Dict[str, Any]:
        if not path.is_file():
            return {}
        try:
            return self._read_json(path)
        except Exception as ex:
            self._error(stage, path, ex)
            return {}

    @staticmethod
    def _inside(path: Path, root: Path) -> bool:
        try:
            path.resolve().relative_to(root.resolve())
            return True
        except (OSError, ValueError):
            return False

    def _candidates(
        self, root: Path, manifest: Dict[str, Any], configured: List[Dict[str, Any]]
    ) -> List[tuple[Path, str, Dict[str, Any]]]:
        result, seen = [], set()

        def add(path: Path, source: str, overrides: Dict[str, Any]) -> None:
            resolved = path.expanduser().resolve()
            key = str(resolved).lower()
            if key in seen:
                return
            seen.add(key)
            if not self._inside(resolved, root):
                self._error("path", resolved, "Skill path escapes module root.")
            elif not resolved.is_file():
                self._error("missing", resolved, "Skill file not found.")
            else:
                result.append((resolved, source, overrides))

        for entry in configured:
            relative = entry.get("file") or entry.get("path")
            if relative:
                add(root / str(relative), "skills.json", entry)

        folder = manifest.get("directories", {}).get("skills", "Skills")
        skill_root = (root / str(folder)).resolve()
        if skill_root.is_dir() and self._inside(skill_root, root):
            for path in sorted(skill_root.rglob("*.md")):
                add(path, "skills_directory", {})
        for path in sorted(root.rglob("*.skill.md")):
            add(path, "filesystem", {})
        return result

    @staticmethod
    def _frontmatter(text: str) -> str:
        match = re.search(
            r"(?s)^\s*\\?---\s*(.*?)\s*\\?---(?:\s|$)",
            text.lstrip("\ufeff"),
        )
        return match.group(1) if match else ""

    @classmethod
    def _parse_list(cls, value: Any) -> List[str]:
        if value is None or value == "":
            return []
        if isinstance(value, (list, tuple, set)):
            return cls._unique(str(item) for item in value)
        text = str(value).strip()
        if text.startswith("[") and text.endswith("]"):
            try:
                parsed = json.loads(text.replace("'", '"'))
                if isinstance(parsed, list):
                    return cls._unique(str(item) for item in parsed)
            except Exception:
                text = text[1:-1]
        return cls._unique(re.split(r"[,;|]", text))

    @classmethod
    def _priority(cls, value: Any) -> int:
        text = str(value if value is not None else "50").strip().lower()
        if text in cls.PRIORITY_NAMES:
            return cls.PRIORITY_NAMES[text]
        try:
            return int(float(text))
        except (TypeError, ValueError):
            return 50

    @staticmethod
    def _enabled(value: Any) -> bool:
        if isinstance(value, bool):
            return value
        return str(value if value is not None else "true").strip().lower() not in {
            "0", "false", "no", "off", "disabled",
        }

    def _extract(
        self, file: Path, overrides: Dict[str, Any], source: str
    ) -> Optional[SkillMetadata]:
        try:
            text = file.read_text(encoding="utf-8-sig", errors="replace")
        except Exception as ex:
            self._error("read", file, ex)
            return None

        raw: Dict[str, Any] = {}
        for line in self._frontmatter(text).splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            key = key.strip().lower()
            if key in self.METADATA_KEYS:
                raw[key] = value.strip().strip('"\'')
        raw.update({key: value for key, value in overrides.items() if key in self.METADATA_KEYS})

        name = str(raw.get("name") or self._display_name(file)).strip()
        aliases = self._parse_list(raw.get("aliases"))
        aliases.extend([self._display_name(file), file.name])
        return SkillMetadata(
            name=name,
            path=file,
            category=self._parse_list(raw.get("category", raw.get("categories"))),
            actions=self._parse_list(raw.get("actions")),
            tags=self._parse_list(raw.get("tags")),
            priority=self._priority(raw.get("priority")),
            enabled=self._enabled(raw.get("enabled")),
            dependencies=self._parse_list(raw.get("dependencies")),
            description=str(raw.get("description") or "").strip(),
            aliases=self._unique(aliases),
            source=source,
            metadata=dict(raw),
        )

    @staticmethod
    def _source_weight(source: str) -> int:
        return {"skills.json": 3, "skills_directory": 2, "filesystem": 1}.get(source, 0)

    def _prefer(self, old: SkillMetadata, new: SkillMetadata) -> bool:
        old_key = (self._source_weight(old.source), int(old.enabled), old.priority)
        new_key = (self._source_weight(new.source), int(new.enabled), new.priority)
        return new_key > old_key

    def _index_aliases(self, key: str, skill: SkillMetadata) -> None:
        for alias in [skill.name, skill.path.name, *skill.aliases]:
            alias_key = self._key(alias)
            if alias_key:
                self.aliases[alias_key] = key

    def register(
        self,
        file: Path,
        enabled: Optional[bool] = None,
        source: str = "filesystem",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[SkillMetadata]:
        overrides = dict(metadata or {})
        if enabled is not None:
            overrides["enabled"] = enabled
        skill = self._extract(Path(file), overrides, source)
        if skill is None:
            return None

        key = self._key(skill.name)
        file_key = self._key(self._display_name(skill.path))
        existing = self.skills.get(key)

        # Preserve a uniquely named file whose copied front matter has a wrong name.
        if existing is not None and file_key != key and file_key not in self.skills:
            self.errors.append({
                "stage": "metadata_name",
                "path": str(skill.path),
                "error": f"Metadata name '{skill.name}' conflicts; registered as filename.",
            })
            skill.metadata["declared_name"] = skill.name
            skill.name = self._display_name(skill.path)
            key = file_key
            existing = None

        if not key:
            self._error("metadata", Path(file), "Skill name is empty.")
            return None
        if existing is not None:
            winner = skill if self._prefer(existing, skill) else existing
            loser = existing if winner is skill else skill
            self.duplicates.append({
                "name": skill.name, "kept": str(winner.path), "ignored": str(loser.path)
            })
            self.skills[key] = winner
            skill = winner
        else:
            self.skills[key] = skill
        self._index_aliases(key, skill)
        return skill

    def _apply_dependencies(self, root: Path) -> None:
        path = root / "dependencies.json"
        data = self._json_or_empty(path, "dependencies")
        for source, dependencies in data.items():
            skill = self.get(source)
            if skill is None:
                continue
            names = [self._display_name(Path(name)) for name in self._parse_list(dependencies)]
            skill.dependencies = self._unique([*skill.dependencies, *names])

    def _apply_skill_map(self, root: Path, manifest: Dict[str, Any]) -> None:
        relative = manifest.get("engine", {}).get("skill_map", "Engine/skill_map.json")
        path = root / str(relative)
        data = self._json_or_empty(path, "skill_map")
        for concept, names in data.items():
            label = self._key(concept)
            for name in names if isinstance(names, list) else []:
                skill = self.get(name)
                if skill is not None and label:
                    skill.tags = self._unique([*skill.tags, label])
                    skill.actions = self._unique([*skill.actions, label])

    def _build_indexes(self) -> None:
        self.by_category.clear()
        self.by_action.clear()
        self.by_tag.clear()
        for skill in self.skills.values():
            for value in skill.category:
                self.by_category.setdefault(value, []).append(skill)
            for value in skill.actions:
                self.by_action.setdefault(value, []).append(skill)
            for value in skill.tags:
                self.by_tag.setdefault(value, []).append(skill)

    def discover(self, module_path: Path) -> Dict[str, SkillMetadata]:
        self.clear()
        self.module_path = Path(module_path).expanduser().resolve()
        manifest = self._json_or_empty(self.module_path / "manifest.json", "manifest")
        config = self._json_or_empty(self.module_path / "skills.json", "skills_json")
        configured = [item for item in config.get("skills", []) if isinstance(item, dict)]
        candidates = self._candidates(self.module_path, manifest, configured)
        self.discovered_files = [path for path, _, _ in candidates]
        for path, source, overrides in candidates:
            self.register(path, source=source, metadata=overrides)
        self._apply_dependencies(self.module_path)
        self._apply_skill_map(self.module_path, manifest)
        self._build_indexes()

        self._log("\n========== SKILL REGISTRY ==========")
        self._log("Files found:", len(self.discovered_files))
        self._log("Registered :", len(self.skills))
        self._log("Duplicates :", len(self.duplicates))
        self._log("Errors     :", len(self.errors))
        self._log("====================================\n")
        return self.skills

    def get(self, name: str) -> Optional[SkillMetadata]:
        key = self._key(name)
        return self.skills.get(self.aliases.get(key, key))

    def categories(self) -> List[str]: return sorted(self.by_category)
    def actions(self) -> List[str]: return sorted(self.by_action)
    def tags(self) -> List[str]: return sorted(self.by_tag)
    def find_by_category(self, value: str): return list(self.by_category.get(self._key(value), []))
    def find_by_action(self, value: str): return list(self.by_action.get(self._key(value), []))
    def find_by_tag(self, value: str): return list(self.by_tag.get(self._key(value), []))
    def enabled(self): return [skill for skill in self.skills.values() if skill.enabled]
    def all(self): return list(self.skills.values())
    def names(self): return sorted(skill.name for skill in self.skills.values())
    def paths(self): return [skill.path for skill in self.skills.values()]
    def exists(self, name: str) -> bool: return self.get(name) is not None

    def remove(self, name: str) -> None:
        skill = self.get(name)
        if skill is None:
            return
        self.skills.pop(self._key(skill.name), None)
        self.aliases = {alias: key for alias, key in self.aliases.items() if key in self.skills}
        self._build_indexes()

    def statistics(self) -> Dict[str, Any]:
        enabled = len(self.enabled())
        return {
            "files_found": len(self.discovered_files), "skills": len(self.skills),
            "enabled": enabled, "disabled": len(self.skills) - enabled,
            "categories": len(self.by_category), "actions": len(self.by_action),
            "tags": len(self.by_tag), "duplicates": len(self.duplicates),
            "errors": len(self.errors),
        }

    def diagnostics(self) -> Dict[str, Any]:
        return {
            "statistics": self.statistics(),
            "module_path": str(self.module_path) if self.module_path else None,
            "duplicates": list(self.duplicates), "errors": list(self.errors),
            "skills": [{
                "name": skill.name, "priority": skill.priority,
                "enabled": skill.enabled, "categories": list(skill.category),
                "actions": list(skill.actions), "tags": list(skill.tags),
                "dependencies": list(skill.dependencies), "path": str(skill.path),
                "source": skill.source,
            } for skill in sorted(
                self.skills.values(), key=lambda item: (-item.priority, item.name.lower())
            )],
        }

    def export_json(self, output_file: Path) -> None:
        Path(output_file).write_text(
            json.dumps(self.diagnostics(), indent=4, ensure_ascii=False), encoding="utf-8"
        )

    def __len__(self) -> int: return len(self.skills)
    def __contains__(self, item: Any) -> bool:
        return self.exists(str(item.name if isinstance(item, SkillMetadata) else item))
    def __iter__(self): return iter(self.skills.values())
    def __repr__(self) -> str: return f"<SkillRegistry skills={len(self.skills)}>"
