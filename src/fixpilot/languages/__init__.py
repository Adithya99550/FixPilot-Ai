"""FixPilot AI languages module - Python-only version.

Provides Python language configuration and detection.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class LanguageConfig:
    """Configuration for a programming language."""
    name: str
    file_extensions: List[str]
    test_frameworks: List[str]
    default_test_command: str
    build_commands: List[str] = None

    def __post_init__(self):
        if self.build_commands is None:
            self.build_commands = []

    def get_test_command(self, framework: str, extra_args: str = "") -> List[str]:
        """Get the test command for the framework."""
        return ["python", "-m", "pytest", "-q"] + (extra_args.split() if extra_args else [])

    def get_build_command(self) -> Optional[List[str]]:
        """Get the build command if any."""
        return None


# Python-only configuration
PYTHON_CONFIG = LanguageConfig(
    name="python",
    file_extensions=[".py"],
    test_frameworks=["pytest", "unittest"],
    default_test_command="python -m pytest -q",
    build_commands=[],
)

LANGUAGE_CONFIGS = {"python": PYTHON_CONFIG}


def get_language_config(language: str) -> Optional[LanguageConfig]:
    """Get language configuration by name."""
    return LANGUAGE_CONFIGS.get(language)


def detect_language(path: Path) -> Optional[str]:
    """Detect the primary language of a project by file extensions."""
    if not path.is_dir():
        return None

    # Check for Python files
    python_files = list(path.rglob("*.py"))
    python_files = [f for f in python_files if not _is_excluded(f, path)]

    if python_files:
        return "python"

    return None


def detect_test_framework(path: Path, language: str) -> Optional[str]:
    """Detect the test framework for a language."""
    if language != "python":
        return None

    # Check for pytest configuration
    pyproject = path / "pyproject.toml"
    setup_cfg = path / "setup.cfg"
    pytest_ini = path / "pytest.ini"

    if pyproject.exists() or setup_cfg.exists() or pytest_ini.exists():
        return "pytest"

    # Check test files for imports
    test_files = list(path.rglob("test_*.py"))
    test_files += list(path.rglob("*_test.py"))
    for test_file in test_files[:5]:
        try:
            content = test_file.read_text(encoding="utf-8")
            if "import pytest" in content or "from pytest" in content:
                return "pytest"
            if "import unittest" in content:
                return "unittest"
        except Exception:
            continue

    return "pytest"  # Default to pytest


def list_supported_languages() -> List[str]:
    """List supported languages."""
    return ["python"]


def _is_excluded(path: Path, root: Path) -> bool:
    """Check if a file should be excluded."""
    try:
        rel = path.relative_to(root)
        parts = rel.parts
        exclude_dirs = {
            ".git", ".venv", "venv", ".env", "node_modules", "__pycache__",
            "build", "dist", "*.egg-info", ".pytest_cache", ".mypy_cache",
        }
        for part in parts:
            if part in exclude_dirs:
                return True
        if path.name.startswith("."):
            return True
    except ValueError:
        return True
    return False