"""Type hint mismatch sample project for FixPilot AI.

This project contains type hint vs implementation mismatches.
"""
from typing import List, Dict, Optional


def get_names(users: List[Dict[str, str]]) -> List[str]:
    """Extract names from a list of user dictionaries.

    Args:
        users: List of user dicts with 'name' key.

    Returns:
        List of names.
    """
    # Bug: returns list of dicts instead of list of strings
    return [user for user in users]


def find_user(users: List[Dict[str, str]], name: str) -> Optional[Dict[str, str]]:
    """Find a user by name.

    Args:
        users: List of user dicts.
        name: Name to search for.

    Returns:
        User dict if found, None otherwise.
    """
    # Bug: returns string instead of dict or None
    for user in users:
        if user["name"] == name:
            return user["name"]
    return "Not found"


def count_items(items: List[int]) -> int:
    """Count the number of items.

    Args:
        items: List of integers.

    Returns:
        The count.
    """
    # Bug: returns the sum instead of count
    return sum(items)


def get_first_item(items: List[str]) -> Optional[str]:
    """Get the first item from a list.

    Args:
        items: List of strings.

    Returns:
        First item or None if empty.
    """
    # Bug: returns int instead of str or None
    if items:
        return len(items[0])
    return 0


def process_data(data: Dict[str, List[int]]) -> Dict[str, int]:
    """Process data dictionary.

    Args:
        data: Dictionary mapping keys to lists of ints.

    Returns:
        Dictionary mapping keys to sums.
    """
    # Bug: returns wrong type - values should be ints but are lists
    result = {}
    for key, values in data.items():
        result[key] = values  # Should be sum(values)
    return result


# Test file
"""Tests for the type hint functions."""
import pytest

from type_hints import get_names, find_user, count_items, get_first_item, process_data


def test_get_names():
    """Getting names works."""
    users = [{"name": "Alice"}, {"name": "Bob"}, {"name": "Charlie"}]
    assert get_names(users) == ["Alice", "Bob", "Charlie"]


def test_find_user():
    """Finding user works."""
    users = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
    assert find_user(users, "Alice") == {"name": "Alice", "age": 30}
    assert find_user(users, "Charlie") is None


def test_count_items():
    """Counting items works."""
    assert count_items([1, 2, 3, 4, 5]) == 5
    assert count_items([]) == 0
    assert count_items([10]) == 1


def test_get_first_item():
    """Getting first item works."""
    assert get_first_item(["apple", "banana"]) == "apple"
    assert get_first_item([]) is None


def test_process_data():
    """Processing data works."""
    data = {"a": [1, 2, 3], "b": [4, 5], "c": [6]}
    assert process_data(data) == {"a": 6, "b": 9, "c": 6}