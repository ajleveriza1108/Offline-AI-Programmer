\# Uncensored Local Writer

\## AI Project Context



> Read this file completely before generating code.



\---



\# Project Goal



This project is building an \*\*offline AI Writing Assistant\*\* that runs completely locally.



No cloud AI.



No OpenAI API.



No Anthropic API.



Everything runs through:



\- llama.cpp

\- GGUF models

\- Python Loader Engine

\- JavaScript Server

\- React Frontend



The objective is to create a professional offline writing assistant similar to Claude Projects, GPTs, and Cline Skills.



\---



\# Current Architecture



```

User

&#x20;       │

&#x20;       ▼

Frontend (React)

&#x20;       │

&#x20;       ▼

serve.cjs

&#x20;       │

&#x20;       ▼

server\_bridge.py

&#x20;       │

&#x20;       ▼

SkillPipeline

&#x20;       │

&#x20;       ▼

Runtime

&#x20;       │

&#x20;       ▼

PromptBuilder

&#x20;       │

&#x20;       ▼

llama.cpp

&#x20;       │

&#x20;       ▼

GGUF Model

```



\---



\# Folder Structure



```

loader/

&#x20;   runtime.py

&#x20;   server\_bridge.py

&#x20;   skill\_pipeline.py

&#x20;   prompt\_builder.py

&#x20;   skill\_router.py

&#x20;   intent\_classifier.py

&#x20;   module\_loader.py

&#x20;   manifest\_loader.py

&#x20;   directory\_loader.py

&#x20;   ...



Skills/



&#x20;   Writing Assistant/



&#x20;       manifest.json



&#x20;       skills.json



&#x20;       System/



&#x20;       Engine/



&#x20;       Intelligence/



&#x20;       Knowledge/



&#x20;       Skills/



&#x20;       Templates/



&#x20;       Evaluator/



&#x20;       Examples/



&#x20;       Personas/



&#x20;       Styles/



&#x20;       Workflows/



&#x20;       Output Formats/



&#x20;       Quality Rules/

```



\---



\# Pipeline



Current execution flow



```

User Prompt



↓



Intent Classifier



↓



Skill Router



↓



Directory Loader



↓



Prompt Builder



↓



server\_bridge.py



↓



serve.cjs



↓



llama.cpp



↓



Answer

```



\---



\# Module System



Each module has



```

manifest.json



skills.json



README.md



Folders

```



Example



```

Skills/



&#x20;   Writing Assistant/



&#x20;   Bible Assistant/



&#x20;   Coding Assistant/



&#x20;   Legal Assistant/



&#x20;   Medical Assistant/

```



The engine must support multiple modules.



\---



\# Runtime Responsibilities



Runtime loads



\- System

\- Engine

\- Intelligence

\- Knowledge

\- Quality Rules



then loads only routed skills.



Do NOT load every file.



Runtime must keep prompt compact.



\---



\# Prompt Builder Responsibilities



Prompt Builder



\- loads markdown

\- loads templates

\- loads evaluator

\- appends user prompt

\- trims context safely



Never cut off the user request.



\---



\# Skill Router Responsibilities



Skill Router chooses only relevant skills.



Example



Business Proposal



↓



Proposal Writer



Business Writer



Grammar Editor



Quality Reviewer



Revision Manager



Not every skill.



\---



\# Intent Classifier



Intent examples



Proposal



Resume



Blog



Book



Email



Technical Writing



SEO



Translation



Summarization



Academic



Documentation



etc.



The classifier should support multiple intents in the future.



\---



\# Design Rules



Keep everything modular.



Small files.



Single responsibility.



Avoid giant Python files.



\---



\# Coding Rules



Always preserve existing architecture.



Never rewrite working code unless requested.



Never change folder structure.



Never remove existing functionality.



Prefer adding modules instead of modifying unrelated code.



Python files should be complete.



JavaScript modifications should be snippets unless explicitly requested.



\---



\# Logging Rules



stdout



ONLY JSON



stderr



Debug messages



Reason



serve.cjs parses stdout using



JSON.parse()



Debug output must never corrupt stdout.



\---



\# Current Communication



serve.cjs



↓



server\_bridge.py



↓



JSON



↓



serve.cjs



↓



JSON.parse()



\---



\# Models



Current backend



llama.cpp



Current format



GGUF



Current context



4096



Prompt size should remain below context limits.



Avoid 60k-character prompts.



\---



\# Skills



Skills are markdown.



Example



Proposal Writer.skill.md



Resume Writer.skill.md



Grammar Editor.skill.md



SEO Writer.skill.md



etc.



Knowledge files



Business Writing.md



Technical Writing.md



Grammar.md



Professional Writing.md



These are reference documents.



\---



\# Long-Term Vision



Create an offline AI workspace supporting:



Writing Assistant



Coding Assistant



Bible Assistant



Research Assistant



Office Assistant



OCR Assistant



PDF Assistant



Image Assistant



Voice Assistant



Prompt Assistant



all using the same loader architecture.



\---



\# Future Features



Dynamic skill loading



Skill chaining



Memory



Conversation history



Project context



Workflow execution



Template recommendation



Evaluator scoring



Quality review



Automatic revisions



Multi-agent orchestration



Plugin system



\---



\# Response Requirements



When modifying code



Always preserve architecture.



Always explain breaking changes.



Always keep compatibility.



Generate production-quality Python.



Avoid placeholders.



Avoid pseudo-code.



Prefer maintainable solutions.



Never simplify the architecture.



\---



\# Current Status



✔ Runtime

✔ Prompt Builder

✔ Skill Pipeline

✔ Server Bridge

✔ Skill Router

✔ Intent Classifier

✔ Directory Loader



Currently integrating dynamic skills into the prompt pipeline.



Next milestones



\- Better Intent Classification

\- Context Optimizer

\- Dynamic Prompt Compression

\- Skill Chaining

\- Multi-module support

\- Memory

\- Plugin API



End of document.

