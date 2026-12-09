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