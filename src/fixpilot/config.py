"""FixPilot AI configuration management - Python-only version.

All security relevant switches default to the *safe* value:
- FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION defaults to False
- FIXPILOT_ALLOW_NETWORK defaults to False (sandboxed test runs are network isolated)
- FIXPILOT_ALLOW_FILE_CREATION / FIXPILOT_ALLOW_FILE_DELETION default to False
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import dotenv_values, load_dotenv

# Load .env file from project root
PROJECT_ROOT = Path(__file__).parent.parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

_FAIL_CLOSED_SWITCHES = (
    "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION",
    "FIXPILOT_ALLOW_LOCAL_RUNNER",
)

_TRUTHY = ("true", "1", "yes", "on")


def _dotenv_raw(name: str) -> Optional[str]:
    """Return the raw value of ``name`` as written in the project's ``.env``."""
    if not ENV_PATH.exists():
        return None
    try:
        values = dotenv_values(ENV_PATH)
    except OSError:
        return None
    raw = values.get(name)
    return raw if raw is not None else None


def _env_bool(name: str, default: bool = False) -> bool:
    """Read a boolean flag from the environment."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in _TRUTHY


def _env_bool_fail_closed(name: str, default: bool = False) -> bool:
    """Read a boolean switch that can never be re-enabled by the environment."""
    value = _env_bool(name, default)

    file_raw = _dotenv_raw(name)
    if (
        file_raw is not None
        and file_raw.strip()
        and file_raw.strip().lower() not in _TRUTHY
    ):
        return False

    return value


def _env_int(name: str, default: int) -> int:
    """Read an integer environment variable, falling back on bad input."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except (TypeError, ValueError):
        import warnings
        warnings.warn(
            f"{name}={raw!r} is not a valid integer; using {default} instead.",
            stacklevel=2,
        )
        return default


def get_config() -> dict:
    """Get configuration as dictionary."""
    return {
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
        "FIXPILOT_MODEL": os.getenv("FIXPILOT_MODEL", "gemini-1.5-flash"),
        "FIXPILOT_LOG_LEVEL": os.getenv("FIXPILOT_LOG_LEVEL", "INFO"),
        "FIXPILOT_DB_PATH": os.getenv("FIXPILOT_DB_PATH", "artifacts/fixpilot.sqlite3"),
        "FIXPILOT_SANDBOX_IMAGE": os.getenv("FIXPILOT_SANDBOX_IMAGE", "fixpilot-python:test"),
        "FIXPILOT_MAX_RETRIES": _env_int("FIXPILOT_MAX_RETRIES", 2),
        "FIXPILOT_TIMEOUT_SECONDS": _env_int("FIXPILOT_TIMEOUT_SECONDS", 120),
        "FIXPILOT_APPROVAL_REQUIRED": _env_bool("FIXPILOT_APPROVAL_REQUIRED", True),
        "FIXPILOT_ANALYSIS_ONLY": _env_bool("FIXPILOT_ANALYSIS_ONLY", False),
        "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": _env_bool_fail_closed(
            "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION", False
        ),
        "FIXPILOT_ALLOW_LOCAL_RUNNER": _env_bool_fail_closed(
            "FIXPILOT_ALLOW_LOCAL_RUNNER", False
        ),
        "FIXPILOT_ALLOW_NETWORK": _env_bool("FIXPILOT_ALLOW_NETWORK", False),
        "FIXPILOT_ALLOW_DEPENDENCY_INSTALL": _env_bool(
            "FIXPILOT_ALLOW_DEPENDENCY_INSTALL", False
        ),
        "FIXPILOT_DEPENDENCY_INSTALL_NETWORK": _env_bool(
            "FIXPILOT_DEPENDENCY_INSTALL_NETWORK", False
        ),
        "FIXPILOT_ALLOW_FILE_CREATION": _env_bool("FIXPILOT_ALLOW_FILE_CREATION", False),
        "FIXPILOT_ALLOW_FILE_DELETION": _env_bool("FIXPILOT_ALLOW_FILE_DELETION", False),
        "FIXPILOT_KEEP_WORKSPACE": _env_bool("FIXPILOT_KEEP_WORKSPACE", False),
        "FIXPILOT_APPLY_TO_ORIGINAL": _env_bool("FIXPILOT_APPLY_TO_ORIGINAL", False),
        "FIXPILOT_REPORTS_DIR": os.getenv("FIXPILOT_REPORTS_DIR", "reports"),
        "PROJECT_ROOT": str(PROJECT_ROOT),
    }


def is_unsafe_local_execution_allowed(config: dict) -> bool:
    """Return True when the user explicitly allowed running target code locally."""
    if not config:
        return False
    return bool(
        config.get("FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION", False)
        or config.get("FIXPILOT_ALLOW_LOCAL_RUNNER", False)
    )