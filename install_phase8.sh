#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${1:-$(pwd)}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_MODULE="$SCRIPT_DIR/Skills/Developer Assistant"
SOURCE_LOADER="$SCRIPT_DIR/loader"
SKILLS_ROOT="$PROJECT_ROOT/Skills"
DESTINATION_MODULE="$SKILLS_ROOT/Developer Assistant"
DESTINATION_LOADER="$PROJECT_ROOT/loader"
BACKUP_ROOT="$PROJECT_ROOT/.phase-backups"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$BACKUP_ROOT/phase8-$STAMP"
BACKUP_MODULE="$BACKUP/Developer Assistant"
BACKUP_LOADER="$BACKUP/loader"

LOADER_FILES=(
  "intent_classifier.py"
  "skill_ranker.py"
  "skill_router.py"
  "persona_loader.py"
  "workflow_loader.py"
  "prompt_builder.py"
)

restore_phase8_backup() {
  echo
  echo "Restoring the files from before Phase 8..."

  rm -rf "$DESTINATION_MODULE"
  if [[ -d "$BACKUP_MODULE" ]]; then
    cp -R "$BACKUP_MODULE" "$DESTINATION_MODULE"
  fi

  for name in "${LOADER_FILES[@]}"; do
    target="$DESTINATION_LOADER/$name"
    saved="$BACKUP_LOADER/$name"
    if [[ -f "$saved" ]]; then
      cp "$saved" "$target"
    else
      rm -f "$target"
    fi
  done

  find "$DESTINATION_LOADER" -type d -name '__pycache__' -prune -exec rm -rf {} + 2>/dev/null || true
  echo "Restore completed from: $BACKUP"
}

if [[ ! -d "$PROJECT_ROOT" ]]; then
  echo "Project folder was not found: $PROJECT_ROOT" >&2
  exit 1
fi
if [[ ! -d "$SKILLS_ROOT" ]]; then
  echo "Project Skills folder was not found: $SKILLS_ROOT" >&2
  exit 1
fi
if [[ ! -d "$DESTINATION_LOADER" ]] || [[ ! -f "$DESTINATION_LOADER/skill_registry.py" ]]; then
  echo "The selected folder does not look like Offline AI Programmer: $PROJECT_ROOT" >&2
  exit 1
fi
if [[ ! -d "$SOURCE_MODULE" ]]; then
  echo "Phase 8 module source was not found: $SOURCE_MODULE" >&2
  exit 1
fi

for name in "${LOADER_FILES[@]}"; do
  if [[ ! -f "$SOURCE_LOADER/$name" ]]; then
    echo "Phase 8 loader source was not found: $SOURCE_LOADER/$name" >&2
    exit 1
  fi
done

mkdir -p "$BACKUP_LOADER"

GITIGNORE="$PROJECT_ROOT/.gitignore"
touch "$GITIGNORE"
for rule in \
  '.phase-backups/' \
  'Skills/Developer Assistant/Test/__pycache__/' \
  'loader/__pycache__/'
do
  if ! grep -Fxq "$rule" "$GITIGNORE"; then
    echo "$rule" >> "$GITIGNORE"
    echo "Added to .gitignore: $rule"
  fi
done

echo "Project: $PROJECT_ROOT"
echo "Backup: $BACKUP"
echo

if [[ -d "$DESTINATION_MODULE" ]]; then
  cp -R "$DESTINATION_MODULE" "$BACKUP_MODULE"
fi

for name in "${LOADER_FILES[@]}"; do
  if [[ -f "$DESTINATION_LOADER/$name" ]]; then
    cp "$DESTINATION_LOADER/$name" "$BACKUP_LOADER/$name"
  fi
done

trap 'restore_phase8_backup' ERR

rm -rf "$DESTINATION_MODULE"
cp -R "$SOURCE_MODULE" "$DESTINATION_MODULE"

for name in "${LOADER_FILES[@]}"; do
  cp "$SOURCE_LOADER/$name" "$DESTINATION_LOADER/$name"
  echo "Installed loader/$name"
done

find "$DESTINATION_LOADER" -type d -name '__pycache__' -prune -exec rm -rf {} + 2>/dev/null || true

PYTHON_BIN="${PYTHON_BIN:-python3}"
for name in "${LOADER_FILES[@]}"; do
  "$PYTHON_BIN" -m py_compile "$DESTINATION_LOADER/$name"
done

"$PYTHON_BIN" "$DESTINATION_MODULE/Test/validate_phase8.py"

trap - ERR

cd "$PROJECT_ROOT"
git status --short || true

echo
echo "Phase 8 installation and validation completed."
echo "Backup retained at: $BACKUP"
