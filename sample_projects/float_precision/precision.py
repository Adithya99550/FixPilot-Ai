"""Float precision sample project for FixPilot AI.

This project contains floating-point precision bugs.
"""


def add_floats(a, b):
    """Add two floating point numbers.

    Args:
        a: First number.
        b: Second number.

    Returns:
        The sum of a and b.
    """
    # Bug: direct equality comparison with floats
    result = a + b
    if result == 0.3:  # This will fail for 0.1 + 0.2
        return "exactly 0.3"
    return result


def compare_floats(a, b):
    """Compare two floating point numbers for equality.

    Args:
        a: First number.
        b: Second number.

    Returns:
        True if equal, False otherwise.
    """
    # Bug: direct equality comparison
    return a == b


def calculate_tax(amount, rate):
    """Calculate tax on an amount.

    Args:
        amount: The amount.
        rate: Tax rate (e.g., 0.08 for 8%).

    Returns:
        The tax amount.
    """
    tax = amount * rate
    # Bug: rounding issue - should use round() or decimal
    return tax


def is_whole_number(n):
    """Check if a float is a whole number.

    Args:
        n: A float number.

    Returns:
        True if n is a whole number.
    """
    # Bug: floating point precision issue
    return n % 1 == 0


def sum_prices(prices):
    """Sum a list of prices.

    Args:
        prices: List of prices.

    Returns:
        Total sum.
    """
    total = 0.0
    for price in prices:
        total += price
    # Bug: accumulated floating point error
    return total


# Test file
"""Tests for the float precision functions."""
import pytest

from precision import add_floats, compare_floats, calculate_tax, is_whole_number, sum_prices


def test_add_floats():
    """Float addition works."""
    assert add_floats(0.1, 0.2) == 0.3
    assert add_floats(1.5, 2.5) == 4.0


def test_compare_floats():
    """Float comparison works."""
    assert compare_floats(0.1 + 0.2, 0.3) is True
    assert compare_floats(1.0, 1.0) is True


def test_calculate_tax():
    """Tax calculation works."""
    assert calculate_tax(100, 0.08) == 8.0
    assert calculate_tax(50, 0.1) == 5.0


def test_is_whole_number():
    """Whole number check works."""
    assert is_whole_number(5.0) is True
    assert is_whole_number(5.5) is False
    assert is_whole_number(0.0) is True


def test_sum_prices():
    """Sum prices works."""
    assert sum_prices([0.1, 0.2, 0.3]) == 0.6
    assert sum_prices([10.99, 5.50]) == 16.49