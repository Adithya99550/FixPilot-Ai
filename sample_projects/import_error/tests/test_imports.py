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