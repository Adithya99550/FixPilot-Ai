"""UnboundLocalError sample project for FixPilot AI.

This project contains UnboundLocalError bugs.
"""


counter = 0


def increment_counter():
    """Increment the global counter."""
    # Bug: tries to modify global without 'global' declaration
    counter += 1
    return counter


total = 0


def add_to_total(value):
    """Add a value to the global total."""
    # Bug: tries to read then write global without 'global' declaration
    total = total + value
    return total


def process_items(items):
    """Process a list of items."""
    result = []
    for item in items:
        # Bug: 'processed' referenced before assignment in some branches
        if item > 0:
            processed = item * 2
        result.append(processed)
    return result


def calculate_average(numbers):
    """Calculate the average of numbers."""
    # Bug: 'count' and 'sum' referenced before assignment if list is empty
    for n in numbers:
        sum += n
        count += 1
    return sum / count


def find_max(values):
    """Find the maximum value."""
    # Bug: 'max_val' referenced before assignment if list is empty
    for v in values:
        if v > max_val:
            max_val = v
    return max_val


def conditional_assignment(x):
    """Assign value conditionally."""
    # Bug: 'result' may be unbound if condition is False
    if x > 0:
        result = "positive"
    return result


def nested_function():
    """Function with nested function accessing outer variable."""
    outer_var = 10

    def inner():
        # Bug: tries to modify outer_var without 'nonlocal'
        outer_var += 5
        return outer_var

    return inner()


# Test file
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