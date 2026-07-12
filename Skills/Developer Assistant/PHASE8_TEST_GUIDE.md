# Phase 8 Test Guide

## Core validation

From the project root:

```powershell
python ".\Skills\Developer Assistant\Test\validate_phase8.py"
```

Core validation uses only Python's standard library and checks the module,
loader replacements, routing, personas, workflows, prompt assembly, installers,
and installed-project integration when available.

## Full validation

```powershell
python ".\Skills\Developer Assistant\Test\validate_phase8.py" --full
```

Full mode additionally attempts:

- `node --check scripts/server/serve.cjs`
- `npm run build` in `app/frontend` when `node_modules` already exists

The test suite does not install packages or access the internet.

## Expected skips

A test is skipped when an optional runtime or project component is unavailable.
The final report shows the number of skipped tests.

## Release recommendation

Run full validation on:

- Windows
- Linux
- macOS

Also manually verify:

- model discovery and loading
- local inference
- hardware acceleration options
- browser launch and shutdown
- long-session memory behavior
- portable or USB operation
- installation from a clean machine
