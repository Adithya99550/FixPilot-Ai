"""Tests for the math operations."""

import pytest

from math_ops import divide, calculate_average, calculate_ratio, safe_divide


def test_divide():
    """Division works correctly."""
    assert divide(10, 2) == 5
    assert divide(7, 2) == 3.5
    assert divide(-6, 3) == -2


def test_calculate_average():
    """Average calculation works."""
    assert calculate_average([1, 2, 3]) == 2
    assert calculate_average([10]) == 10
    assert calculate_average([2, 4, 6, 8]) == 5


def test_calculate_ratio():
    """Ratio calculation works."""
    assert calculate_ratio(5, 10) == 50
    assert calculate_ratio(3, 4) == 75


def test_safe_divide():
    """Safe division handles zero correctly."""
    assert safe_divide(10, 2) == 5
    assert safe_divide(10, 0) is None
    assert safe_divide(10, 0, default=0) == 0