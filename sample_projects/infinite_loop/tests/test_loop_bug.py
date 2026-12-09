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