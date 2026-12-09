"""Infinite loop sample project for FixPilot AI.

This project contains an infinite loop bug.
"""


def countdown(n):
    """Count down from n to 0.

    Args:
        n: Starting number (positive integer).

    Returns:
        List of numbers from n down to 0.
    """
    result = []
    # Bug: condition never becomes False for positive n
    while n >= 0:
        result.append(n)
        n = n - 1  # This should be n -= 1, but there's a typo
        n = n + 1  # Bug: this line cancels out the decrement!
    return result


def find_target(numbers, target):
    """Find the index of target in numbers.

    Args:
        numbers: A list of numbers.
        target: The number to find.

    Returns:
        The index of target, or -1 if not found.
    """
    i = 0
    # Bug: missing increment of i - infinite loop if target not at index 0
    while i < len(numbers):
        if numbers[i] == target:
            return i
    return -1


def process_until_done(items):
    """Process items until a 'done' marker is found.

    Args:
        items: A list of items.

    Returns:
        List of processed items before 'done'.
    """
    result = []
    i = 0
    # Bug: accesses items[i] without bounds check - IndexError if 'done' not found
    while items[i] != "done":
        result.append(items[i].upper())
        i += 1
    return result


# Test file
"""Tests for the loop functions."""
import pytest

from loop_bug import countdown, find_target, process_until_done


def test_countdown():
    """Countdown works correctly."""
    assert countdown(3) == [3, 2, 1, 0]
    assert countdown(0) == [0]
    assert countdown(1) == [1, 0]


def test_find_target():
    """Finding target works."""
    assert find_target([1, 2, 3, 4], 3) == 2
    assert find_target([10, 20, 30], 10) == 0
    assert find_target([1, 2, 3], 5) == -1


def test_process_until_done():
    """Processing until done works."""
    assert process_until_done(["a", "b", "done", "c"]) == ["A", "B"]
    assert process_until_done(["x", "done"]) == ["X"]