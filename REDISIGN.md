# FixPilot AI - Python Only Bug Fixer

## Architecture

```
src/fixpilot/
├── __init__.py
├── cli.py              # version, doctor, run commands
├── config.py
├── dashboard.py        # Streamlit app
├── storage/
│   ├── __init__.py
│   └── database.py     # SQLite (keep existing)
├── sandbox/
│   ├── __init__.py
│   └── docker_executor.py  # Simplified Python test runner in Docker
├── languages/
│   ├── __init__.py
│   └── python.py       # Python language config
├── diagnostics/
│   ├── __init__.py
│   ├── pytest_parser.py  # Keep only pytest
│   ├── static_analyzer.py  # NEW: detect Python bugs without tests
│   └── traceback_parser.py
├── llm/
│   ├── __init__.py
│   └── provider.py     # Gemini provider
├── agents/
│   ├── __init__.py
│   ├── investigator.py # Root cause analysis
│   ├── planner.py      # Repair plan
│   └── repairer.py     # Generate patches
├── patching/
│   ├── __init__.py
│   ├── validator.py    # Validate patches
│   └── delivery.py     # Apply to original
├── scanner/
│   ├── __init__.py
│   └── project_scanner.py  # Python-only scanner
├── schemas/
│   ├── __init__.py
│   ├── python.py       # Python-specific schemas
│   ├── investigation.py
│   ├── repair_plan.py
│   └── patch.py
├── reporting/
│   ├── __init__.py
│   └── markdown_report.py
└── logging_config.py

tests/
├── unit/
├── integration/
└── e2e/
```

**Removed:**
- Language registry (go.py, javascript.py, rust.py, java.py)
- Jest, go_test, cargo_test, junit parsers
- review, audit, history, show, export, clone, scan commands
- Complex retry manager
- Go/Rust/OpenCV baselines

## CLI Commands

```bash
# Version
fixpilot version

# Check env (Python + Docker + Gemini)
fixpilot doctor

# Fix any Python bug (with Docker sandbox)
fixpilot run <path> [--analysis-only] [--yes]
```

## Docker Executable

Minimal Docker image: `fixpilot-python:test`
- Python 3.11+
- pytest, pydantic
- Executes `python -m pytest` in isolated container

## Workflow

1. **Scan Python project** (find .py files, detect pytest setup)
2. **Static Analysis** (AST-based bug detection)
3. **Run baseline pytest** in Docker
4. **LLM Investigation** (if tests fail or static analysis finds bugs)
5. **Generate patch**
6. **Apply in Docker group**
7. **Verify**
8. **Deliver** (user-approved)

## Static Analysis (Python)

Using AST (Abstract Syntax Tree):
- Unreachable code
- Unused imports
- Type errors (simple)
- Error handling issues
- Security issues

## Storage

SQLite keeps run history with:
- run_id, project_path, status
- test_output, patch_applied, verified
- timestamp

## Dashboard

Streamlit app showing:
- Fix history table
- Status summary (success/failure counts)
- Individual run details
- Reports list
