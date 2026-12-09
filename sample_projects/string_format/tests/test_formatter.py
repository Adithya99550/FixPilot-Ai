"""Tests for the string formatting functions."""

import pytest

from formatter import format_greeting, format_items, format_percentage, format_user_info, format_coordinates


def test_format_greeting():
    """Greeting formatting works."""
    assert format_greeting("Alice", 30) == "Hello, Alice! You are 30 years old."
    assert format_greeting("Bob", 25) == "Hello, Bob! You are 25 years old."


def test_format_items():
    """Items formatting works."""
    assert format_items(["apple", "banana", "cherry"]) == "Items: apple, banana, cherry"


def test_format_percentage():
    """Percentage formatting works."""
    assert format_percentage(0.75) == "75.00%"
    assert format_percentage(0.5) == "50.00%"


def test_format_user_info():
    """User info formatting works."""
    user = {"name": "Alice", "email": "alice@example.com", "age": 30}
    assert format_user_info(user) == "User: Alice, Email: alice@example.com, Age: 30"


def test_format_coordinates():
    """Coordinate formatting works."""
    assert format_coordinates(10, 20) == "(10, 20)"
    assert format_coordinates(-5, 5) == "(-5, 5)"