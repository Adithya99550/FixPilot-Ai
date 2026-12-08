# FixPilot AI: Python Bug Fixer

> **Fix any Python bug — failing tests + static analysis**

FixPilot AI is an autonomous self-healing agent for Python projects. It detects bugs through failing tests and static analysis, investigates root causes using LLMs, generates patches, verifies them in an isolated Docker sandbox, and optionally delivers verified fixes to your codebase.

## Features

- **Test-Driven Repair**: Fixes failing pytest tests automatically
- **Static Analysis**: Detects 10+ bug patterns without tests (bare `except`, mutable defaults, division by zero, SQL injection, path traversal, etc.)
- **Docker Sandbox**: All test execution runs in isolated containers — never on your host
- **LLM-Powered**: Uses Gemini for root cause analysis and patch generation
- **SQLite History**: Persistent run history with full audit trail
- **Streamlit Dashboard**: Web UI for viewing fix history, run details, and statistics
- **Verified Delivery**: Patches only applied to original project after verification + explicit approval

## Quick Start

### Prerequisites
- Python 3.10+
- Docker (required for sandboxed test execution)
- Gemini API key (for LLM-powered repair)

### Installation
```bash
pip install -e ".[dev]"
```

### Configuration
```bash
export GEMINI_API_KEY="your-api-key"
export FIXPILOT_DB_PATH="artifacts/fixpilot.sqlite3"
export FIXPILOT_REPORTS_DIR="reports"
```

### Usage
```bash
# Run repair on a Python project
fixpilot run /path/to/python/project

# Analysis only (no patches applied)
fixpilot run /path/to/project --analysis-only

# Auto-approve patches (skip interactive approval)
fixpilot run /path/to/project --yes

# Check environment
fixpilot doctor

# View version
fixpilot version

# Launch dashboard
streamlit run src/fixpilot/dashboard.py
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌────────────────┐
│   Scan      │────▶│  Baseline    │────▶│  Diagnostics   │
│  Project    │     │  Tests       │     │  + Static      │
└─────────────┘     └──────────────┘     │  Analysis      │
                                          └───────┬────────┘
                                                  ▼
┌─────────────┐     ┌──────────────┐     ┌────────────────┐
│  Delivery   │◀────│  Verification│◀────│  Investigation │
│  (Optional) │     │  Loop        │     │  (LLM)         │
└─────────────┘     └──────────────┘     └───────┬────────┘
                                                  ▼
                                          ┌────────────────┐
                                          │    Planning    │
                                          └───────┬────────┘
                                                  ▼
                                          ┌────────────────┐
                                          │    Patching    │
                                          └────────────────┘
```

### Pipeline Stages

1. **Scan** — Detect Python project, pytest config, source/test files
2. **Baseline** — Run tests in Docker sandbox to capture failures
3. **Static Analysis** — AST-based bug detection (runs even if tests pass)
4. **Diagnostics** — Parse pytest output + static issues into structured evidence
5. **Investigation** — LLM analyzes evidence, proposes root cause hypotheses
6. **Planning** — Creates repair plan with target files and constraints
7. **Patching** — LLM generates unified diff patches
8. **Verification** — Re-run tests in sandbox; loop until verified or max retries
9. **Delivery** — Apply verified patch to original project (with backup + approval)

## Static Analysis Rules

| Rule | Description |
|------|-------------|
| `BareExcept` | Bare `except:` catches everything including `KeyboardInterrupt` |
| `MutableDefault` | Mutable default arguments (`def f(x=[])`) |
| `DivisionByZero` | Literal division by zero |
| `SqlInjection` | String formatting in SQL queries |
| `PathTraversal` | User input used in file paths without validation |
| `CommandInjection` | `shell=True` with user input in subprocess |
| `DictKeyAccess` | Direct dict access that may raise `KeyError` |
| `ListIndexAccess` | Direct list indexing that may raise `IndexError` |
| `UnusedImport` | Imported but never used |
| `UndefinedVariable` | Variable referenced before assignment |

## Dashboard

Launch the Streamlit dashboard:
```bash
streamlit run src/fixpilot/dashboard.py
```

Pages:
- **Run History** — Filterable table of all runs with status
- **Run Details** — Full diagnostics, attempts, patches, verification
- **Statistics** — Success rate, status distribution, runs over time

## Project Structure

```
src/fixpilot/
├── agents/           # LLM agents (Investigator, Planner, Repairer, Verifier, RetryManager)
├── cli.py            # CLI commands (version, doctor, run)
├── config.py         # Configuration management
├── dashboard.py      # Streamlit dashboard
├── diagnostics/      # pytest parser, traceback parser, static analyzer
├── languages/        # Python language config
├── llm/              # Gemini provider abstraction
├── patching/         # Patch validator, delivery
├── reporting/        # Markdown report generator
├── repository/       # Git fetcher
├── sandbox/          # Docker executor
├── scanner/          # Project scanner
├── schemas/          # Pydantic models
├── storage/          # SQLite database
└── workflow/         # Workflow engine
```

## Configuration (Environment Variables)

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | Required | Gemini API key for LLM |
| `FIXPILOT_MODEL` | `gemini-1.5-flash` | LLM model to use |
| `FIXPILOT_DB_PATH` | `artifacts/fixpilot.sqlite3` | SQLite database path |
| `FIXPILOT_REPORTS_DIR` | `reports` | Report output directory |
| `FIXPILOT_SANDBOX_IMAGE` | `fixpilot-python:test` | Docker sandbox image |
| `FIXPILOT_TIMEOUT_SECONDS` | `120` | Test execution timeout |
| `FIXPILOT_MAX_RETRIES` | `2` | Max repair attempts |
| `FIXPILOT_APPROVAL_REQUIRED` | `true` | Require user approval for patches |
| `FIXPILOT_APPLY_TO_ORIGINAL` | `false` | Auto-apply verified patches |
| `FIXPILOT_LOG_LEVEL` | `INFO` | Logging level |

## Limitations

- **Needs a failing test or static issue** — No failures = nothing to fix
- **Docker required** — Tests run in sandboxed containers
- **Python only** — No multi-language support
- **LLM can be wrong** — Always review patches before applying
- **Passing tests ≠ correctness** — Fixes are test-driven, not formally verified

## License

MIT
