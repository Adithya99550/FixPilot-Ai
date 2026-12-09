"""ZeroDivisionError sample project for FixPilot AI.

This project contains a ZeroDivisionError bug.
"""


def divide(a, b):
    """Divide a by b.

    Args:
        a: Numerator.
        b: Denominator.

    Returns:
        The result of a / b.

    Raises:
        ZeroDivisionError: If b is zero.
    """
    # Bug: no check for division by zero
    return a / b


def calculate_average(numbers):
    """Calculate the average of a list of numbers.

    Args:
        numbers: A list of numbers.

    Returns:
        The average of the numbers.
    """
    total = sum(numbers)
    count = len(numbers)
    # Bug: no check for empty list (len = 0)
    return total / count


def calculate_ratio(numerator, denominator):
    """Calculate the ratio of two values.

    Args:
        numerator: The numerator.
        denominator: The denominator.

    Returns:
        The ratio as a percentage.
    """
    # Bug: no check for zero denominator
    return (numerator / denominator) * 100


def safe_divide(a, b, default=None):
    """Safely divide a by b, returning default on zero division.

    Args:
        a: Numerator.
        b: Denominator.
        default: Value to return if division by zero.

    Returns:
        The result of a / b, or default if b is zero.
    """
    # Bug: the logic is inverted - returns default when b is NOT zero
    if b != 0:
        return default
    return a / b


# Test file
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