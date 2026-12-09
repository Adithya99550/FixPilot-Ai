"""Import error sample project for FixPilot AI.

This project contains import-related bugs.
"""


# Bug: importing non-existent module
from nonexistent_module import some_function


# Bug: importing non-existent name from existing module
from math import nonexistent_function


# Bug: circular import (would need two files)
# This is just a placeholder - actual circular imports need multiple files
def get_os_module():
    """Get the os module."""
    # Bug: re-importing inside function with wrong name
    import operating_system as os  # Should be import os
    return os


# Bug: relative import error
try:
    from . import sibling_module  # Won't work when run as script
except ImportError:
    sibling_module = None


# Bug: importing from wrong package
try:
    from requests import get, post, put, delete, patch, head, options
    from urllib.request import urlopen as requests_get  # Wrong: assigns to requests_get
except ImportError:
    pass


# Bug: wildcard import pollution
from math import *  # Pollutes namespace


def use_imports():
    """Try to use the imported names."""
    # These will fail due to the import bugs above
    try:
        result = some_function()
    except NameError:
        result = "import failed"

    try:
        result2 = nonexistent_function(5)
    except NameError:
        result2 = "import failed"

    return result, result2


# Test file
"""Tests for the import functions."""
import pytest

from imports import get_os_module, use_imports


def test_get_os_module():
    """Getting os module works."""
    os_module = get_os_module()
    assert hasattr(os_module, "path")
    assert hasattr(os_module, "environ")


def test_use_imports():
    """Using imports works."""
    result1, result2 = use_imports()
    # Currently these fail due to import bugs
    # After fix, they should work properly
    pass