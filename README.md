# LTWYL

LTWYL is a local-first coding practice app for Python and C++. It starts from a CLI, serves a browser IDE, runs submissions in Docker, checks visible and hidden tests, and stores multi-user progress in SQLite.

## Current MVP

- Local browser IDE launched by `ltwyl serve`
- Multi-user local profiles
- JSON task definitions
- SQLite progress, attempts, completions, topic mastery, and generated-task planning records
- Modular adaptive-learning interfaces for importers, normalizers, validators, difficulty models, skill models, recommenders, syntax analyzers, and tutorial providers
- Versioned model outputs for difficulty estimates, skill state, syntax observations, and recommendations
- Python submissions tested with pytest-style `test_*` functions and plain `assert`s inside Docker
- C++ submissions compiled with `g++` and tested with `assert` harnesses inside Docker
- Temporary submission directories, no Docker network, CPU/memory limits, and timeouts
- Optional seed/dev-fixture tasks for Python, C++, and scientific/numerical practice
- Optional built-in deterministic template fixture library for testing adaptive infrastructure
- Runtime import of downloaded MBPP and Exercism Python tasks when `datasets/` is present

## Requirements

- Python 3.10+
- Docker Desktop or Docker Engine

The first submission for each language may take longer while Docker pulls `python:3.12-slim` or `gcc:14`.

## Run The IDE

```powershell
python -m ltwyl.cli serve --open
```

Then open:

```text
http://127.0.0.1:8765
```

If you install the package locally later, the equivalent command is:

```powershell
ltwyl serve --open
```

On Windows, you can also use:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_server.ps1
```

## Local Package Install

For a local installable command during development:

```powershell
python -m pip install -e .
ltwyl serve --open
```

The package includes bundled browser assets and seed tasks under the Python package, while repo-local `web/`
and `tasks/` folders are still preferred when running from a checkout. Runtime data stays local by default in
`.ltwyl/`, and can be moved with:

```powershell
$env:LTWYL_DATA_DIR = "C:\ltwyl-data"
$env:LTWYL_DB = "C:\ltwyl-data\ltwyl.sqlite3"
$env:LTWYL_TASKS_DIR = "C:\my-ltwyl-tasks"
```

Startup diagnostics are available at:

```text
http://127.0.0.1:8765/api/health
```

That endpoint reports whether web assets, tasks, Docker, data paths, and optional extracted datasets are available.
The current deployment target is a reliable local package. A hosted web service should be treated as a later hardening
step because remote execution needs stronger authentication, sandboxing, rate limiting, and operational isolation.

## CLI Commands

```powershell
python -m ltwyl.cli users create ada
python -m ltwyl.cli users switch ada
python -m ltwyl.cli tasks list
python -m ltwyl.cli tasks list --all
python -m ltwyl.cli tasks show python.easy.hello_function
python -m ltwyl.cli submit python.easy.hello_function solution.py
python -m ltwyl.cli progress
python -m ltwyl.cli library stats
```

## Task Schema

Tasks are JSON files under `tasks/`.

```json
{
  "id": "python.easy.hello_function",
  "title": "Return a Greeting",
  "language": "python",
  "difficulty": "easy",
  "topics": ["functions", "strings"],
  "track": "general",
  "prompt": "Implement greet(name).",
  "entrypoint": "solution.py",
  "starter_code": "def greet(name):\n    pass\n",
  "visible_tests": ["from solution import greet\n\ndef test_visible():\n    assert greet('Ada') == 'Hello, Ada!'"],
  "hidden_tests": ["from solution import greet\n\ndef test_hidden():\n    assert greet('') == 'Hello, !'"],
  "unlocks": ["python.easy.list_stats"],
  "generation_tags": {
    "concept": "functions",
    "next_difficulty": "easy"
  }
}
```

## Runner Design

The app uses a small runner abstraction:

- `PythonDockerRunner` writes `solution.py` and pytest-style test files into a temporary directory, then runs an offline assert-based harness in Docker.
- `CppDockerRunner` writes `solution.cpp` and an assert-based harness, compiles with `g++`, then runs the binary in Docker.
- Future runners can add Docker image customization, language servers, AI evaluation, Catch2, GoogleTest, or a stronger sandbox.

## Modular Adaptive Architecture

The app keeps coding-specific behavior behind pluggable interfaces:

```text
ContentImporter -> TaskNormalizer -> TaskValidator -> DifficultyModel -> Library Task
Submission -> Runner -> SyntaxAnalyzer -> SkillModel -> RecommendationPolicy
```

Default components:

```text
importer = local_json_task_importer_v1
normalizer = json_task_normalizer_v1
validator = basic_task_validator_v1
difficulty_model = hybrid_static_v1
skill_model = weighted_mastery_v1
recommender = weak_skill_gain_v1
python_analyzer = python_ast_v1
cpp_analyzer = cpp_tokens_v1
tutorial_provider = static_tutorial_provider_v1
```

Useful local APIs:

```text
GET /api/components
GET /api/recommendations
GET /api/library
GET /api/library-stats
GET /api/tutor/config
POST /api/tutor
```

By default, the runtime task set uses downloaded external datasets only. Local authored tasks and template fixtures are disabled unless explicitly enabled:

```powershell
$env:LTWYL_INCLUDE_AUTHORED_TASKS = "1"
$env:LTWYL_INCLUDE_BUILTIN_LIBRARY = "1"
$env:LTWYL_BUILTIN_LIBRARY_SIZE = "100"
```

Future Exercism, MBPP, AI, Elo/BKT, or non-coding-domain components should register through the same component registry rather than changing the API/UI contract.

## In-App Documentation

While the server is running:

```text
http://127.0.0.1:8765/implementation.html
http://127.0.0.1:8765/references.html
```

The implementation page explains the current architecture, task schema, runners, SQLite tables, model registry, and reproducibility commands. The references page documents what the app currently uses and which datasets/algorithms are researched future candidates.

## Syntax Tutor

The Syntax Trees page includes an `Ask Tutor` button on each syntax card. The tutor panel pre-fills an editable prompt from the card. Users can edit or clear that prompt, then send it to one of two provider modes:

- `Local OpenAI-compatible`: calls a local `/v1/chat/completions` endpoint from the backend.
- `OpenRouter`: calls OpenRouter from the backend using environment variables.

Tutor settings can be edited in the app and saved to `.ltwyl/tutor_settings.json`, which is ignored by git. The syntax page can also scan common local OpenAI-compatible endpoints, including Ollama on port `11434` and LM Studio on port `1234`.

Environment variables still work as defaults:

```powershell
$env:LTWYL_TUTOR_LOCAL_ENDPOINT = "http://localhost:11434/v1/chat/completions"
$env:LTWYL_TUTOR_LOCAL_MODEL = "llama3.2"
```

OpenRouter is supported through backend environment variables so the API key is not entered into the browser:

```powershell
$env:LTWYL_OPENROUTER_API_KEY = "..."
$env:LTWYL_OPENROUTER_MODEL = "provider/model-name"
```

Restart the server after changing these variables.

## Downloaded Dataset Sources

Raw external sources downloaded for future importers are documented in:

```text
datasets/SOURCES.md
```

The raw archives and extracted folders are intentionally ignored by git:

```text
datasets/raw/
datasets/extracted/
```

Current default import status:

- MBPP full JSONL is normalized into Python tasks with inferred difficulty labels.
- Exercism Python practice exercises are normalized into Python tasks with source-provided difficulty labels.
- Exercism C++ is downloaded but not yet normalized because its tests require a CMake/Catch2 runner adapter.
- Local authored seed tasks and deterministic template variants are development fixtures, not part of the default server library.

## AI-Generated Task Path

When a user passes a task, the app records a planned generated task in SQLite with the parent task and a prompt seed. The MVP does not call an AI service yet; this is the extension point for the main R&D direction: generating new problems based on solved tasks, topic mastery, and difficulty.

## Verify

```powershell
python -m unittest discover -s tests
```
