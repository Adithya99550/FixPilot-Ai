"""FixPilot AI CLI entry point - Python-only version."""

import argparse
import sys
from pathlib import Path

from fixpilot.config import get_config, is_unsafe_local_execution_allowed
from fixpilot.sandbox.docker_executor import DockerUnavailableError
from fixpilot.storage.database import Storage
from fixpilot.workflow.engine import WorkflowEngine

# Version string
__version__ = "1.0.0"


def _configure_console_encoding() -> None:
    """Force UTF-8 console output."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


def main():
    """FixPilot CLI main entry."""
    _configure_console_encoding()

    parser = argparse.ArgumentParser(
        prog="fixpilot",
        description="FixPilot AI: Python Bug Fixer - Fix any Python bug (tests + static analysis)",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Version command
    parser_version = subparsers.add_parser("version", help="Display FixPilot version")
    parser_version.set_defaults(func=cmd_version)

    # Doctor command
    parser_doctor = subparsers.add_parser("doctor", help="Check environment and configuration")
    parser_doctor.set_defaults(func=cmd_doctor)

    # Run command
    parser_run = subparsers.add_parser("run", help="Run FixPilot repair workflow on Python project")
    parser_run.add_argument("path", help="Path to the Python project to repair")
    parser_run.add_argument(
        "--analysis-only",
        action="store_true",
        help="Run in analysis-only mode, no patch application",
    )
    parser_run.add_argument(
        "--yes",
        "-y",
        action="store_true",
        help="Auto-approve patches without interactive prompt",
    )
    parser_run.add_argument(
        "--apply-to-original",
        action="store_true",
        help="Apply the verified patch to the original project (requires approval)",
    )
    parser_run.set_defaults(func=cmd_run)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    config = get_config()
    args.func(args, config)


def cmd_version(args, config):
    """Display FixPilot version."""
    print(f"FixPilot AI version {__version__}")


def cmd_doctor(args, config):
    """Check environment and configuration."""
    print("FixPilot Doctor")
    print("=" * 40)
    print(f"Python version: {sys.version}")
    print(f"FixPilot model: {config.get('FIXPILOT_MODEL', 'gemini-1.5-flash')}")
    print(f"Log level: {config.get('FIXPILOT_LOG_LEVEL', 'INFO')}")
    print(f"Approval required: {config.get('FIXPILOT_APPROVAL_REQUIRED', True)}")
    print(f"Max retries: {config.get('FIXPILOT_MAX_RETRIES', 2)}")
    print(f"Timeout seconds: {config.get('FIXPILOT_TIMEOUT_SECONDS', 120)}")
    print(f"Database path: {config.get('FIXPILOT_DB_PATH', 'artifacts/fixpilot.sqlite3')}")
    print(f"Sandbox image: {config.get('FIXPILOT_SANDBOX_IMAGE', 'fixpilot-python:test')}")

    # Docker check
    docker_available = False
    docker_detail = "not installed"
    try:
        from fixpilot.sandbox.docker_executor import DockerExecutor

        docker_available = DockerExecutor(config)._check_docker_available()
        docker_detail = "daemon reachable" if docker_available else "installed but daemon not running"
    except Exception as e:
        docker_detail = f"check failed: {e}"

    # Sandbox policy
    unsafe_local = is_unsafe_local_execution_allowed(config)
    print()
    print("Sandbox policy")
    print("-" * 40)
    print(f"Execution mode: {'Docker sandbox' if docker_available else ('UNSAFE local runner' if unsafe_local else 'BLOCKED (no sandbox)')}")
    print(f"Unsafe local execution allowed: {unsafe_local}")
    print(f"Network in sandbox allowed: {config.get('FIXPILOT_ALLOW_NETWORK', False)}")
    print(f"Dependency installation allowed: {config.get('FIXPILOT_ALLOW_DEPENDENCY_INSTALL', False)}")
    print(f"Patch may create files: {config.get('FIXPILOT_ALLOW_FILE_CREATION', False)}")
    print(f"Patch may delete files: {config.get('FIXPILOT_ALLOW_FILE_DELETION', False)}")
    if not docker_available and not unsafe_local:
        print("  [!] A run will be BLOCKED - the target code would have to run on this host.")
    elif not docker_available and unsafe_local:
        print("  [!] UNSAFE: the target code will run directly on this host.")


def cmd_run(args, config):
    """Run FixPilot repair workflow."""
    project_path = Path(args.path)

    if not project_path.is_dir():
        print(f"Error: '{args.path}' is not a valid directory.")
        return

    run_config = dict(config)
    run_config["target_path"] = str(project_path)
    run_config["mode"] = "analysis" if args.analysis_only else "repair"

    print("=" * 60)
    print(f"FixPilot AI: Initializing workflow on {project_path.resolve()}")
    print("Language: Python")
    print("Test Framework: pytest")
    print("=" * 60)

    try:
        engine = WorkflowEngine(config=run_config)
        analysis_only = bool(args.analysis_only or run_config.get("FIXPILOT_ANALYSIS_ONLY", False))
        result = engine.execute(
            project_path=project_path,
            analysis_only=analysis_only,
            auto_approve=args.yes,
            apply_to_original=args.apply_to_original,
        )
    except DockerUnavailableError as e:
        print("=" * 60)
        print("BLOCKED: Docker sandbox unavailable")
        print("=" * 60)
        print(str(e))
        sys.exit(2)
    except Exception as e:
        print(f"Workflow error: {e}")
        sys.exit(1)

    # Exit non-zero when the repair was not verified
    status = str(result.get("status", "")).upper()
    if status and status not in ("SUCCESS", "NO_TESTS"):
        sys.exit(1)