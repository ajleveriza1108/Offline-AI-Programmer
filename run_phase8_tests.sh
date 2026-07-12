#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${1:-$(pwd)}"
MODE="${2:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_VALIDATOR="$PROJECT_ROOT/Skills/Developer Assistant/Test/validate_phase8.py"
PACKAGE_VALIDATOR="$SCRIPT_DIR/Skills/Developer Assistant/Test/validate_phase8.py"

if [[ -f "$PROJECT_VALIDATOR" ]]; then
  VALIDATOR="$PROJECT_VALIDATOR"
elif [[ -f "$PACKAGE_VALIDATOR" ]]; then
  VALIDATOR="$PACKAGE_VALIDATOR"
else
  echo "validate_phase8.py was not found." >&2
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"
ARGS=("$VALIDATOR")
if [[ "$MODE" == "--full" ]]; then
  ARGS+=("--full")
fi

"$PYTHON_BIN" "${ARGS[@]}"
