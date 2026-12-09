"""Tests for the closure functions."""

import pytest

from closures import create_multipliers, create_handlers, create_callbacks, create_accumulators


def test_create_multipliers():
    """Multipliers work correctly."""
    multipliers = create_multipliers()
    assert multipliers[0](10) == 10  # 1 * 10
    assert multipliers[1](10) == 20  # 2 * 10
    assert multipliers[2](10) == 30  # 3 * 10


def test_create_callbacks():
    """Callbacks return correct values."""
    callbacks = create_callbacks(["a", "b", "c"])
    assert callbacks[0]() == "a"
    assert callbacks[1]() == "b"
    assert callbacks[2]() == "c"


def test_create_accumulators():
    """Accumulators work correctly."""
    accs = create_accumulators()
    assert accs[0](5) == 15   # 10 + 5
    assert accs[1](5) == 105  # 100 + 5
    assert accs[2](5) == 1005 # 1000 + 5