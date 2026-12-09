"""Tests for the unbound local functions."""

import pytest

from unbound import increment_counter, add_to_total, process_items, calculate_average, find_max, conditional_assignment, nested_function


def test_increment_counter():
    """Incrementing counter works."""
    global counter
    counter = 0
    assert increment_counter() == 1
    assert increment_counter() == 2
    assert increment_counter() == 3


def test_add_to_total():
    """Adding to total works."""
    global total
    total = 0
    assert add_to_total(5) == 5
    assert add_to_total(10) == 15
    assert add_to_total(-3) == 12


def test_process_items():
    """Processing items works."""
    assert process_items([1, 2, 3]) == [2, 4, 6]
    assert process_items([0, -1, 5]) == [0, -2, 10]  # Bug: 0 not processed


def test_calculate_average():
    """Calculating average works."""
    assert calculate_average([1, 2, 3]) == 2
    assert calculate_average([10]) == 10
    assert calculate_average([2, 4, 6, 8]) == 5


def test_find_max():
    """Finding max works."""
    assert find_max([1, 5, 3, 9, 2]) == 9
    assert find_max([-5, -1, -10]) == -1
    assert find_max([42]) == 42


def test_conditional_assignment():
    """Conditional assignment works."""
    assert conditional_assignment(5) == "positive"
    assert conditional_assignment(-1) == "negative"  # Bug: returns "positive" or fails


def test_nested_function():
    """Nested function works."""
    assert nested_function() == 15