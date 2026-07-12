# Developer Assistant

The Developer Assistant is the complete skill module for **Offline AI Programmer**.

## Final Phase 8 contents

- **49 active skills**
- **9 expert personas**
- **10 advanced workflows**
- developer-specific routing
- persona and workflow selection
- dependency-aware prompt construction
- prompt-preservation safeguards
- shared knowledge, templates, quality rules, output formats, and examples
- regression and installed-project integration tests

## Domains

1. Shared Development
2. Programming
3. Web Development
4. Prompt Engineering

## Install

Use the Phase 8 installer from the extracted package:

```powershell
powershell -ExecutionPolicy Bypass -File ".\install_phase8.ps1"
```

## Core validation

```powershell
python ".\Skills\Developer Assistant\Test\validate_phase8.py"
```

## Full validation

```powershell
python ".\Skills\Developer Assistant\Test\validate_phase8.py" --full
```

Expected final line:

```text
PHASE 8 VALIDATION PASSED
```

Full mode performs optional Node.js and frontend checks only when their existing
local prerequisites are available. It does not install packages or use the
internet.
