# Offline AI Programmer — Project Context

> Read this file completely before generating or modifying code.

## Project Goal

Offline AI Programmer is a cross-platform local AI development workspace focused on three primary domains:

1. Programming
2. Web Development
3. Prompt Engineering

The project preserves the existing local AI runtime, model management, image generation, speech-to-text, and text-to-speech capabilities while replacing the former writing-specific skill package with a modular developer-assistance system.

The application is intended to run on Windows, Linux, and supported macOS systems using local models and local backend processes after required runtimes and model files have been installed.

## Core Technology

- Python loader engine
- React and Vite frontend
- JavaScript server layer
- llama.cpp-compatible GGUF text models
- Local image-generation backend
- Whisper-compatible speech-to-text backend
- Kokoro text-to-speech runtime

## Current Architecture

```text
User
  |
  v
React Frontend
  |
  v
scripts/server/serve.cjs
  |
  v
loader/server_bridge.py
  |
  v
SkillPipeline
  |
  v
Runtime
  |
  v
IntentClassifier
  |
  v
SkillRouter
  |
  v
PromptBuilder
  |
  v
Local llama.cpp Backend
  |
  v
GGUF Model
```

## Target Skill Module

The new primary module is:

```text
Skills/Developer Assistant/
```

Planned module structure:

```text
Skills/
├── Core/
└── Developer Assistant/
    ├── manifest.json
    ├── dependencies.json
    ├── skills.json
    ├── README.md
    ├── Skills/
    │   ├── Shared/
    │   ├── Programming/
    │   ├── Web Development/
    │   └── Prompt Engineering/
    ├── Personas/
    ├── Knowledge/
    ├── Templates/
    ├── Workflows/
    ├── Quality Rules/
    ├── Output Formats/
    ├── Examples/
    └── Test/
```

## Primary Intent Groups

### Shared Development

- requirements analysis
- technical planning
- solution architecture
- file-structure planning
- dependency analysis
- compatibility review
- documentation generation
- quality review
- revision management

### Programming

- code generation
- code explanation
- debugging
- error-log analysis
- code review
- refactoring
- test generation
- algorithm design
- performance optimization
- security review
- API development
- database development
- command-line development
- Git and GitHub assistance

### Web Development

- HTML
- CSS
- JavaScript
- TypeScript
- React
- frontend development
- backend development
- full-stack development
- responsive design
- accessibility
- web performance
- web security
- authentication
- SEO
- browser debugging
- deployment guidance

### Prompt Engineering

- prompt writing
- prompt refinement
- system prompt design
- task decomposition
- persona design
- context building
- few-shot example design
- structured output design
- prompt evaluation
- prompt testing
- prompt optimization
- model adaptation
- prompt debugging
- prompt-injection review
- RAG prompt design
- agent workflow design

## Loader Responsibilities

The loader must:

- discover modules dynamically
- load only relevant skills
- resolve skill dependencies
- preserve the user's full current request
- keep prompt size within model limits
- avoid loading every resource for every request
- expose diagnostics without corrupting JSON output
- remain reusable for future modules

## Prompt-Builder Requirements

The PromptBuilder must:

- include only the selected developer skills and required dependencies
- preserve code blocks exactly when supplied by the user
- keep file paths, filenames, commands, URLs, identifiers, and error messages intact
- avoid inventing unseen file contents
- distinguish proposed code from code that was actually executed
- never claim tests passed unless a real test runner returned that result
- provide complete replacement files when the user explicitly requests complete files
- clearly label partial snippets and insertion points

## Developer Output Contracts

Generated development responses should normally:

1. identify the affected files
2. explain the root cause or design decision
3. provide complete and usable code when requested
4. include installation, build, test, and run commands when relevant
5. preserve unrelated working functionality
6. mention assumptions and unverified behavior
7. consider Windows, Linux, and macOS compatibility
8. avoid placeholders unless the user explicitly requests a scaffold

## Coding Rules

- Preserve the existing modular architecture.
- Prefer small files with single responsibilities.
- Do not rewrite unrelated working code.
- Avoid hidden breaking changes.
- Include error handling for realistic failure modes.
- Use secure defaults.
- Keep secrets out of source code.
- Validate external input.
- Use platform-independent paths where practical.
- Do not claim filesystem, terminal, browser, Git, build, test, or deployment actions occurred unless an integrated tool actually performed them.

## Communication Rules

The JavaScript server parses structured output from Python processes.

- stdout must contain only the expected machine-readable output when JSON is required.
- diagnostics and debugging messages must go to stderr.
- logging must never corrupt the response parsed by `serve.cjs`.

## Cross-Platform Requirements

The project targets:

- Windows through `windows.bat`
- Linux through `linux.sh`
- macOS through `mac.sh`

Platform-specific commands must be labeled clearly. Do not give PowerShell syntax as Command Prompt syntax, and do not give Bash syntax as Windows syntax.

## Current Status

Completed:

- standalone Git repository created
- generic loader engine retained
- React frontend retained
- local model and media workspaces retained
- former Writing Assistant module removed
- generic `Skills/Core` configuration retained

In progress:

- remaining writing-specific references cleanup
- Developer Assistant module
- programming intent classification
- developer-specific prompt contracts
- skill routing tests
- project rebranding

## Next Milestones

1. Finish removing obsolete writing-specific files and references.
2. Add the Developer Assistant module manifest and registries.
3. Create the first shared, programming, web-development, and prompt-engineering skills.
4. Update intent classification and prompt contracts.
5. Add routing and regression tests.
6. Update the frontend wording and project documentation.
7. Validate Windows, Linux, and macOS launch paths.

## Long-Term Direction

The architecture should remain extensible so additional modules can be added later without replacing the core loader.
