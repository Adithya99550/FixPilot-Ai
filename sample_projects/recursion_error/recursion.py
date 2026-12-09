"""RecursionError sample project for FixPilot AI.

This project contains a RecursionError bug due to missing base case.
"""


def factorial(n):
    """Calculate the factorial of n.

    Args:
        n: A non-negative integer.

    Returns:
        n! (factorial of n).
    """
    # Bug: missing base case for n == 0, will recurse infinitely
    return n * factorial(n - 1)


def fibonacci(n):
    """Calculate the nth Fibonacci number.

    Args:
        n: A non-negative integer.

    Returns:
        The nth Fibonacci number.
    """
    # Bug: base cases are wrong - should be n <= 1 return n
    if n <= 0:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


def count_down(n):
    """Recursively count down from n to 0.

    Args:
        n: Starting number.

    Returns:
        List of numbers from n down to 0.
    """
    # Bug: no base case - infinite recursion
    return [n] + count_down(n - 1)


def sum_list(items):
    """Recursively sum a list of numbers.

    Args:
        items: A list of numbers.

    Returns:
        The sum of all numbers.
    """
    # Bug: no base case for empty list
    return items[0] + sum_list(items[1:])


# Test file
"""Tests for the recursive functions."""
import pytest

from recursion import factorial, fibonacci, count_down, sum_list


def test_factorial():
    """Factorial works correctly."""
    assert factorial(0) == 1
    assert factorial(1) == 1
    assert factorial(5) == 120


def test_fibonacci():
    """Fibonacci works correctly."""
    assert fibonacci(0) == 0
    assert fibonacci(1) == 1
    assert fibonacci(5) == 5
    assert fibonacci(10) == 55


def test_count_down():
    """Count down works correctly."""
    assert count_down(3) == [3, 2, 1, 0]
    assert count_down(0) == [0]


def test_sum_list():
    """Sum list works correctly."""
    assert sum_list([1, 2, 3]) == 6
    assert sum_list([10]) == 10
    assert sum_list([-1, 1]) == 0