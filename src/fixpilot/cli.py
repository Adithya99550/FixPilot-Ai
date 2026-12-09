"""FixPilot AI CLI entry point - Python-only version."""

import argparse
import sys
from pathlib import Path

from fixpilot.config import get_config, is_unsafe_local_execution_allowed
from fixpilot.sandbox.docker_executor import DockerExecutor, DockerUnavailableError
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


def _print_banner() -> None:
    """Print FixPilot banner with quick-start help."""
    print(f"FixPilot AI v{__version__}")
    print("Autonomous Python Bug Fixer - Test-driven + Static Analysis")
    print()
    print("Usage: fixpilot <command> [options]")
    print()
    print("Commands:")
    print("  version          Show version information")
    print("  doctor           Check environment, Docker, and configuration")
    print("  start-docker     Start Docker Desktop and wait for daemon")
    print("  run              Run repair workflow on a Python project")
    print()
    print("Quick Start:")
    print("  fixpilot doctor                      # Check setup")
    print("  fixpilot start-docker                # Ensure Docker is running")
    print("  fixpilot run my_project              # Standard repair (interactive)")
    print("  fixpilot run my_project -y           # Non-interactive (auto-approve in sandbox)")
    print("  fixpilot run my_project --apply-to-original  # Also apply fix to original project")
    print("  fixpilot run my_project -y --apply-to-original  # Fully automated")
    print()
    print("Two-Stage Approval:")
    print("  Stage 1 (sandbox):  Approve each patch attempt in disposable workspace")
    print("  Stage 2 (original): Apply verified patch to original project (--apply-to-original)")
    print()
    print("Run 'fixpilot <command> --help' for detailed options.")


def main():
    """FixPilot CLI main entry."""
    _configure_console_encoding()

    parser = argparse.ArgumentParser(
        prog="fixpilot",
        description="FixPilot AI: Python Bug Fixer - Fix any Python bug (tests + static analysis)",
        add_help=False,  # We'll handle help manually for better formatting
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Version command
    parser_version = subparsers.add_parser("version", help="Display FixPilot version", add_help=False)
    parser_version.add_argument("-h", "--help", action="help", help="Show this help message and exit")
    parser_version.set_defaults(func=cmd_version)

    # Doctor command
    parser_doctor = subparsers.add_parser("doctor", help="Check environment and configuration", add_help=False)
    parser_doctor.add_argument("-h", "--help", action="help", help="Show this help message and exit")
    parser_doctor.set_defaults(func=cmd_doctor)

    # Start-docker command
    parser_start_docker = subparsers.add_parser("start-docker", help="Start Docker Desktop and wait for daemon", add_help=False)
    parser_start_docker.add_argument("-h", "--help", action="help", help="Show this help message and exit")
    parser_start_docker.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Maximum seconds to wait for Docker to start (default: 30)",
    )
    parser_start_docker.add_argument(
        "--no-auto-start",
        action="store_true",
        help="Only check Docker status, do not attempt to start Docker Desktop",
    )
    parser_start_docker.set_defaults(func=cmd_start_docker)

    # Run command
    parser_run = subparsers.add_parser("run", help="Run FixPilot repair workflow on Python project", add_help=False)
    parser_run.add_argument("-h", "--help", action="help", help="Show this help message and exit")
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
        help="Auto-approve patches without interactive prompt (Stage 1)",
    )
    parser_run.add_argument(
        "--apply-to-original",
        action="store_true",
        help="Apply the verified patch to the original project (Stage 2, requires approval)",
    )
    parser_run.set_defaults(func=cmd_run)

    # Check for explicit --help or -h on root
    if len(sys.argv) == 1 or sys.argv[1] in ("-h", "--help"):
        _print_banner()
        sys.exit(0)

    args = parser.parse_args()

    if not args.command:
        _print_banner()
        sys.exit(1)

    config = get_config()
    args.func(args, config)


def cmd_version(args, config):
    """Display FixPilot version."""
    print(f"FixPilot AI version {__version__}")


def cmd_start_docker(args, config):
    """Start Docker Desktop and wait for daemon to be ready."""
    print("FixPilot Docker Auto-Start")
    print("=" * 40)

    executor = DockerExecutor(config)

    if executor.is_available():
        print("✓ Docker daemon is already running and reachable.")
        return

    if args.no_auto_start:
        print("✗ Docker daemon is not running.")
        print("  (Auto-start disabled via --no-auto-start)")
        sys.exit(1)

    print("Docker daemon not available. Attempting to start Docker Desktop...")
    print(f"Waiting up to {args.timeout} seconds for Docker to become ready...")

    if executor.ensure_docker_running(timeout=args.timeout, auto_start=True):
        print("✓ Docker daemon started successfully!")
    else:
        print("✗ Failed to start Docker daemon within the timeout period.")
        print("  Please start Docker Desktop manually and try again.")
        sys.exit(1)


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

    # Docker check with auto-start attempt
    docker_available = False
    docker_detail = "not installed"
    executor = DockerExecutor(config)

    print()
    print("Docker Status")
    print("-" * 40)

    if executor.is_available():
        docker_available = True
        docker_detail = "daemon reachable"
        print(f"Docker: {docker_detail} ✓")
    else:
        print("Docker: daemon not reachable")
        print("Attempting to auto-start Docker Desktop...")

        if executor.ensure_docker_running(timeout=15, auto_start=True):
            docker_available = True
            docker_detail = "auto-started and reachable"
            print(f"Docker: {docker_detail} ✓")
        else:
            docker_detail = "auto-start failed or timed out"
            print(f"Docker: {docker_detail} ✗")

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

    # Check Docker availability early, with auto-start attempt
    executor = DockerExecutor(run_config)
    if not executor.is_available():
        print("Docker daemon not reachable. Attempting to start Docker Desktop...")
        if not executor.ensure_docker_running(timeout=30, auto_start=True):
            print("=" * 60)
            print("BLOCKED: Docker sandbox unavailable")
            print("=" * 60)
            print("Docker is not available on this system.")
            print("Sandboxed execution requires Docker.")
            print("Please start Docker Desktop manually or run 'fixpilot start-docker'.")
            sys.exit(2)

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