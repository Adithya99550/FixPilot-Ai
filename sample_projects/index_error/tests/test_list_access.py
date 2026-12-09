"""Tests for the list access functions."""

import pytest

from list_access import get_element, get_last_element


def test_get_element_valid_index():
    """Valid index returns the correct element."""
    items = [10, 20, 30]
    assert get_element(items, 0) == 10
    assert get_element(items, 1) == 20
    assert get_element(items, 2) == 30


def test_get_element_negative_index():
    """Negative index works from the end."""
    items = [10, 20, 30]
    assert get_element(items, -1) == 30
    assert get_element(items, -2) == 20


def test_get_last_element():
    """Getting the last element works correctly."""
    assert get_last_element([1, 2, 3]) == 3
    assert get_last_element([10]) == 10