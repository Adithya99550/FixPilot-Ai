"""IndexError sample project for FixPilot AI.

This project contains an IndexError bug when accessing a list beyond its bounds.
"""


def get_element(items, index):
    """Get an element from a list at the given index.

    Args:
        items: A list of items.
        index: The index to access.

    Returns:
        The item at the given index.

    Raises:
        IndexError: If the index is out of bounds.
    """
    # Bug: no bounds checking - will raise IndexError for invalid indices
    return items[index]


def get_last_element(items):
    """Get the last element of a list.

    Args:
        items: A non-empty list.

    Returns:
        The last element of the list.
    """
    # Bug: uses len(items) instead of len(items) - 1
    return items[len(items)]


# Test file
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