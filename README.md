# FixPilot AI

**FixPilot AI: Autonomous Software Debugging and Self-Healing Agent**

A controlled agentic system that scans Python projects, detects failing tests or runtime errors, investigates the root cause using code and diagnostic evidence, proposes a repair, applies an approved patch in an isolated environment, reruns tests, and either verifies the repair or safely stops and reports failure.

## Problem Statement

Software developers spend substantial time reproducing failures, reading stack traces, locating relevant source code, forming repair hypotheses, editing code, and rerunning tests. Conventional AI assistants can explain errors or suggest code, but a developer often has to coordinate the full debugging loop manually. FixPilot aims to automate that loop while preserving user control, traceability, and safety.

## Features

- Python-only support with pytest as the test framework
- Repository scanning and automatic test framework discovery
- Diagnostic collection and Python traceback parsing (pytest)
- Static bug detection (AST-based analysis, no failing test required)
- LLM-powered root cause investigation
- Structured repair planning
- Minimal unified diff patch generation
- Sandboxed patch application and verification (Docker sandbox, mandatory)
- Bounded retry with rollback
- Local history, SQLite persistence, and Markdown report storage
- Streamlit monitoring dashboard
- GitHub repository cloning integration
- CLI commands for workflow management

## Architecture

The system follows a workflow through these stages:
`SCAN_PROJECT → BASELINE_TEST → STATIC_ANALYSIS → COLLECT_DIAGNOSTICS → INVESTIGATE → PLAN_REPAIR → GENERATE_PATCH → VALIDATE_PATCH → AWAIT_APPROVAL → APPLY_PATCH → POST_PATCH_TEST → VERIFY → RETRY_DECISION → FINALIZE_REPORT`

## Requirements

- Python 3.10+
- Docker (mandatory for sandboxed test execution)
- Gemini API key (or mockable LLM provider interface)

## Setup

1. Clone the repository
2. Install dependencies: `pip install -e .`
3. Copy `.env.example` to `.env` and configure `GEMINI_API_KEY`
4. Ensure Docker is running: `docker ps`
5. Run `fixpilot doctor` to verify the environment

> **Windows note:** the CLI forces UTF-8 console output, so `→` and em dashes in
> its messages will not crash a `cp1252` console.

## CLI Usage

The command set is:

| Command | Purpose |
|---------|---------|
| `fixpilot` | Show banner with quick-start guide (no args) |
| `fixpilot version` | Print the FixPilot version |
| `fixpilot doctor` | Check environment, config, sandbox policy, **auto-start Docker** |
| `fixpilot start-docker` | **Start Docker Desktop and wait for daemon** |
| `fixpilot run <path-or-url>` | Run the full repair workflow |

```bash
# Show banner / quick-start guide
fixpilot

# Environment & System Doctor (with Docker auto-start)
fixpilot doctor

# Start Docker Desktop explicitly
fixpilot start-docker
fixpilot start-docker --timeout 60
fixpilot start-docker --no-auto-start

# Version
fixpilot version

# Run repair workflow (various modes)
fixpilot run <project-path-or-github-url>
fixpilot run <project-path> --analysis-only
fixpilot run <project-path> --yes
fixpilot run <project-path> --apply-to-original

# Dashboard
streamlit run src/fixpilot/dashboard.py
```

### Exit Codes

| Command | `0` | `1` | `2` |
|---------|-----|-----|-----|
| `fixpilot run` | Repair verified, or no tests to repair | Repair not verified / workflow failed | Run blocked because the Docker sandbox was unavailable |

### Complete `fixpilot run` Options Reference

| Flag | Alias | Description |
|------|-------|-------------|
| `--analysis-only` | | Run analysis only — no patches generated or applied |
| `--yes` | `-y` | Auto-approve all patches in the disposable workspace (skips Stage 1 prompts) |
| `--apply-to-original` | | After successful verification, offer to apply the patch to the original project (Stage 2 prompt) |

### `fixpilot start-docker` Options

| Flag | Description |
|------|-------------|
| `--timeout` | Maximum seconds to wait for Docker to start (default: 30) |
| `--no-auto-start` | Only check Docker status, do not attempt to start Docker Desktop |

### Common Usage Patterns

```bash
# 1. Quick health check (auto-starts Docker if needed)
fixpilot doctor

# 2. Explicitly start Docker Desktop
fixpilot start-docker

# 3. Dry-run analysis only (no changes anywhere)
fixpilot run my_project --analysis-only

# 4. Standard repair in isolated workspace (prompts before each patch attempt)
fixpilot run my_project

# 5. Non-interactive repair in workspace (auto-approves patches in sandbox)
fixpilot run my_project -y

# 6. Full workflow: repair + prompt to apply verified fix to original project
fixpilot run my_project --apply-to-original

# 7. Fully automated: repair + auto-apply to original (no prompts at all)
fixpilot run my_project -y --apply-to-original

# 8. Run on a GitHub repository (clones, repairs, reports)
fixpilot run https://github.com/user/repo

# 9. Run on GitHub with auto-apply to local clone
fixpilot run https://github.com/user/repo -y --apply-to-original
```

### Two-Stage Approval Flow

| Stage | When | Prompt | Controlled By |
|-------|------|--------|---------------|
| **Stage 1** | Before each patch attempt in disposable workspace | `Approve and apply this patch? [y/N]:` | `--yes` / `-y` skips |
| **Stage 2** | After patch verified (tests pass), before writing to original project | `Apply the verified patch to the ORIGINAL project? [y/N]:` | `--apply-to-original` triggers |

### Docker Auto-Start Behavior

Both `fixpilot doctor` and `fixpilot run` automatically attempt to start Docker Desktop if the daemon is not reachable:

- **Windows**: Launches `Docker Desktop.exe` from standard install paths or via `start docker://`
- **macOS**: Opens `/Applications/Docker.app` via `open -a Docker`
- **Linux**: Attempts `systemctl start docker`

The auto-start polls for daemon readiness (up to 30s by default, configurable via `--timeout` on `start-docker`). If Docker cannot be started, the run is **blocked** (exit code 2) — target code is never executed on the host.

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

## Security

- Target code isolation via Docker sandbox (network disabled, memory/CPU/PIDs limited, non-root user, capabilities dropped)
- Path containment on every patch: absolute paths, `..` traversal and protected paths are rejected, and the target must resolve inside the disposable workspace
- Test files listed in the repair plan are protected — a patch cannot "fix" a test by editing it
- Prompt-injection defenses and secret redaction
- Secrets (e.g., API keys) are never logged or persisted in reports/db
- The GitHub token is sent via an `Authorization` header and is never written into a clone's `.git/config`

### Sandbox policy

A sandbox failure is **BLOCKED**, not a host fallback.
If Docker is unavailable the run is refused — target project code is never executed on the host.

### Safety switches

Everything below is **off by default**:

| Variable | Effect |
|----------|--------|
| `FIXPILOT_ALLOW_NETWORK` | Let the sandbox container reach the network |
| `FIXPILOT_ALLOW_DEPENDENCY_INSTALL` | Install project dependencies inside the sandbox |
| `FIXPILOT_ALLOW_FILE_CREATION` | Let a patch create new files |
| `FIXPILOT_ALLOW_FILE_DELETION` | Let a patch delete files |
| `FIXPILOT_KEEP_WORKSPACE` | Keep the disposable workspace after a run |

Every switch is **fail-safe**: an unset *or blank* variable keeps the default,
so a stray `FIXPILOT_APPROVAL_REQUIRED=` line can never silently disable the
human approval gate.

## Dashboard

Launch the Streamlit dashboard:
```bash
streamlit run src/fixpilot/dashboard.py
```

Pages:
- **Run History** — Filterable table of all runs with status
- **Run Details** — Full diagnostics, attempts, patches, verification
- **Statistics** — Success rate, status distribution, runs over time

## Honest Limitations

- **It cannot fix what isn't tested or flagged.** No failing test and no static issue → it reports "nothing to repair."
- **Passing tests don't guarantee correctness** — the fix might be wrong even if tests pass.
- **LLM diagnosis can be wrong or incomplete.**
- **Docker is mandatory** — the sandbox image (`fixpilot-python:test`) is required; without Docker the run is blocked.
- **Human approval may be required** before a patch is applied (unless `--yes` / auto-approve is set).
- **The LLM sometimes returns an unusable diff.** FixPilot validates the diff and retries with feedback; if it still fails the run reports "no patch" rather than claiming a repair it cannot apply.
- **A patch cannot create or delete files by default.** Enable `FIXPILOT_ALLOW_FILE_CREATION` / `FIXPILOT_ALLOW_FILE_DELETION` if a repair legitimately needs to.

> **In short:** FixPilot is a **test-driven self-healing agent** — it fixes failing tests and static analysis issues in Python projects, running everything inside a Docker sandbox.
