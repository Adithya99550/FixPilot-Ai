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