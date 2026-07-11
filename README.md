# Offline AI Programmer

Offline AI Programmer is a cross-platform local AI workspace being rebuilt for **Programming**, **Web Development**, and **Prompt Engineering**.

It preserves the existing local AI runtime and media tools while replacing the previous writing-focused skill package with a modular Developer Assistant.

## Project status

This repository is currently in active conversion.

| Area | Status |
|---|---|
| Local text-model runtime | Retained |
| React frontend | Retained |
| Image generation | Retained |
| Speech-to-text | Retained |
| Text-to-speech | Retained |
| Windows launcher | Retained |
| Linux launcher | Retained |
| macOS launcher | Retained |
| Former writing module | Removed |
| Developer Assistant module | In progress |
| Programming skills | In progress |
| Web Development skills | In progress |
| Prompt Engineering skills | In progress |

Do not treat unfinished skills as implemented until their module files and tests are present in the repository.

## Intended capabilities

### Programming

- requirements analysis
- architecture and file planning
- code generation and explanation
- debugging and error-log analysis
- code review and refactoring
- unit and integration test generation
- API and database development
- Git and GitHub assistance
- performance, compatibility, and security review

### Web Development

- HTML, CSS, JavaScript, and TypeScript
- React frontend development
- backend and full-stack planning
- responsive design and accessibility
- authentication and API integration
- browser debugging
- web performance and deployment guidance

### Prompt Engineering

- prompt writing and refinement
- system prompt design
- structured output design
- few-shot examples
- prompt evaluation and testing
- local-model prompt optimization
- RAG and agent workflow design
- prompt-injection review

## Existing local workspaces

The base application currently includes local workspaces for:

- text chat through llama.cpp-compatible GGUF models
- image generation through supported local checkpoints
- speech-to-text through a local Whisper-compatible backend
- text-to-speech through a local Kokoro runtime
- model management and local output history

Internet access may be required for initial setup and model downloads. After required runtimes and model files are installed, supported inference tasks are intended to run locally.

## Download from GitHub

1. Open the repository page.
2. Select **Code**.
3. Select **Download ZIP**.
4. Extract the ZIP completely.
5. Open the extracted folder before launching the application.

Repository:

```text
https://github.com/ajleveriza1108/Offline-AI-Programmer
```

Git users can clone it with:

```bash
git clone https://github.com/ajleveriza1108/Offline-AI-Programmer.git
cd Offline-AI-Programmer
```

## Launch

### Windows

Double-click:

```text
windows.bat
```

PowerShell alternative:

```powershell
.\windows.bat
```

### Linux

```bash
chmod +x linux.sh
./linux.sh
```

### macOS

```bash
chmod +x mac.sh
./mac.sh
```

The current packaged macOS path is intended for supported Apple Silicon systems.

## Local addresses

The preferred local services are:

```text
Frontend:  http://localhost:1420
Image API: begins at http://127.0.0.1:8080
Text API:  http://127.0.0.1:10086 after a GGUF model is loaded
```

The frontend may select another local port if `1420` is already occupied.

## Models

Model files are not committed to this repository.

### Text models

Use compatible single-file GGUF chat, instruct, or coder models and place imported files in:

```text
app/llm-models/
```

### Image models

Place compatible single-file image checkpoints in:

```text
app/models/
```

Model weights may have licenses that differ from this repository's license. Review each model's terms before use or redistribution.

## Target folder structure

```text
Offline-AI-Programmer/
├── Skills/
│   ├── Core/
│   └── Developer Assistant/
│       ├── manifest.json
│       ├── dependencies.json
│       ├── skills.json
│       ├── Skills/
│       │   ├── Shared/
│       │   ├── Programming/
│       │   ├── Web Development/
│       │   └── Prompt Engineering/
│       ├── Personas/
│       ├── Knowledge/
│       ├── Templates/
│       ├── Workflows/
│       ├── Quality Rules/
│       ├── Output Formats/
│       ├── Examples/
│       └── Test/
├── app/
├── loader/
├── scripts/
├── launcher.py
├── windows.bat
├── linux.sh
└── mac.sh
```

## Development rules

- Preserve working base functionality during the conversion.
- Keep skills small, focused, and independently testable.
- Load only the resources required for the current request.
- Do not claim code was executed or tested unless it actually was.
- Keep Python diagnostic output on stderr when stdout is reserved for JSON.
- Keep downloaded models, generated outputs, caches, and secrets out of Git.
- Maintain Windows, Linux, and macOS compatibility where practical.

## Verify the source

Python loader syntax check:

```bash
python -m compileall -q loader
```

Frontend build check:

```bash
cd app/frontend
npm install
npm run build
```

## Roadmap

1. Remove remaining writing-specific files and hardcoded intents.
2. Complete rebranding to Offline AI Programmer.
3. Add the Developer Assistant manifest and skill registry.
4. Add the first shared developer skills.
5. Add programming, web-development, and prompt-engineering skills.
6. Add routing, prompt-contract, compatibility, and regression tests.
7. Publish a tested initial release.

## License

The repository is licensed under the terms in [LICENSE](LICENSE).

Bundled runtimes, upstream engines, and downloaded model weights may use separate licenses.
