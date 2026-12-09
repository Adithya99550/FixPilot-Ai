"""String formatting sample project for FixPilot AI.

This project contains string formatting bugs.
"""


def format_greeting(name, age):
    """Format a greeting message.

    Args:
        name: The person's name.
        age: The person's age.

    Returns:
        A greeting string.
    """
    # Bug: missing placeholder for age
    return "Hello, {}! You are years old.".format(name)


def format_items(items):
    """Format a list of items.

    Args:
        items: A list of items.

    Returns:
        A formatted string.
    """
    # Bug: wrong number of placeholders
    return "Items: {}, {}, {}".format(items[0], items[1])


def format_percentage(value):
    """Format a value as a percentage.

    Args:
        value: A decimal value (e.g., 0.75).

    Returns:
        A percentage string.
    """
    # Bug: wrong format specifier
    return "{:2f}%".format(value * 100)


def format_user_info(user):
    """Format user information.

    Args:
        user: A dictionary with 'name', 'email', 'age' keys.

    Returns:
        A formatted string.
    """
    # Bug: wrong key names in format string
    return "User: {username}, Email: {email}, Age: {age}".format(
        username=user["name"], email=user["email"], age=user["age"]
    )


def format_coordinates(x, y):
    """Format coordinates.

    Args:
        x: X coordinate.
        y: Y coordinate.

    Returns:
        Formatted coordinate string.
    """
    # Bug: swapped placeholders
    return "({}, {})".format(y, x)


# Test file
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