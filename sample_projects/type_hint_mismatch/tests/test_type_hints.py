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