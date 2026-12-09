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