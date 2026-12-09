"""NameError sample project for FixPilot AI.

This project contains NameError bugs.
"""


def calculate_area(radius):
    """Calculate the area of a circle.

    Args:
        radius: The radius of the circle.

    Returns:
        The area of the circle.
    """
    # Bug: uses 'pi' instead of 'math.pi' or 3.14159
    return pi * radius ** 2


def greet_user(name):
    """Greet a user by name.

    Args:
        name: The user's name.

    Returns:
        A greeting string.
    """
    # Bug: typo in variable name
    return f"Hello, {nmae}!"  # Should be 'name'


def process_data(data):
    """Process a list of data items.

    Args:
        data: A list of items.

    Returns:
        The processed result.
    """
    result = []
    for item in data:
        # Bug: 'processed_item' not defined - should be 'item * 2'
        result.append(processed_item)
    return result


def get_config(setting):
    """Get a configuration value.

    Args:
        setting: The setting name.

    Returns:
        The setting value.
    """
    config = {
        "debug": True,
        "timeout": 30,
        "retries": 3
    }
    # Bug: typo in dictionary key access
    return config[seting]  # Should be 'setting'


class Calculator:
    """A simple calculator class."""

    def __init__(self):
        self.result = 0

    def add(self, value):
        """Add a value to the result."""
        # Bug: typo in attribute name
        self.reslut += value  # Should be 'self.result'
        return self.result


def factorial(n):
    """Calculate factorial recursively.

    Args:
        n: A non-negative integer.

    Returns:
        n!
    """
    if n <= 1:
        return 1
    # Bug: typo in function name
    return n * factrial(n - 1)  # Should be 'factorial'


def format_message(template, **kwargs):
    """Format a message template.

    Args:
        template: The template string.
        **kwargs: Values to substitute.

    Returns:
        The formatted message.
    """
    # Bug: uses undefined variable 'values' instead of 'kwargs'
    return template.format(**values)


# Test file
"""Tests for the NameError functions."""
import pytest
import math

from names import calculate_area, greet_user, process_data, get_config, Calculator, factorial, format_message


def test_calculate_area():
    """Area calculation works."""
    assert abs(calculate_area(1) - math.pi) < 0.001
    assert abs(calculate_area(2) - 4 * math.pi) < 0.001
    assert abs(calculate_area(0) - 0) < 0.001


def test_greet_user():
    """Greeting works."""
    assert greet_user("Alice") == "Hello, Alice!"
    assert greet_user("Bob") == "Hello, Bob!"


def test_process_data():
    """Processing data works."""
    assert process_data([1, 2, 3]) == [2, 4, 6]
    assert process_data([]) == []


def test_get_config():
    """Getting config works."""
    assert get_config("debug") is True
    assert get_config("timeout") == 30
    assert get_config("retries") == 3


def test_calculator():
    """Calculator works."""
    calc = Calculator()
    assert calc.add(5) == 5
    assert calc.add(10) == 15
    assert calc.add(-3) == 12


def test_factorial():
    """Factorial works."""
    assert factorial(0) == 1
    assert factorial(1) == 1
    assert factorial(5) == 120


def test_format_message():
    """Message formatting works."""
    assert format_message("Hello, {name}!", name="Alice") == "Hello, Alice!"
    assert format_message("{a} + {b} = {c}", a=1, b=2, c=3) == "1 + 2 = 3"