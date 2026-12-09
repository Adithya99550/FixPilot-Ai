"""Late binding closure sample project for FixPilot AI.

This project contains a late binding closure bug.
"""


def create_multipliers():
    """Create a list of multiplier functions.

    Returns:
        List of functions, each multiplying by a different number.
    """
    multipliers = []
    for i in range(1, 4):
        # Bug: late binding - all functions capture the same variable 'i'
        multipliers.append(lambda x: x * i)
    return multipliers


def create_handlers():
    """Create event handlers for buttons.

    Returns:
        List of handler functions, each with a different button ID.
    """
    handlers = []
    for button_id in ["btn1", "btn2", "btn3"]:
        # Bug: late binding - all handlers capture the same 'button_id'
        handlers.append(lambda: print(f"Clicked {button_id}"))
    return handlers


def create_callbacks(values):
    """Create callbacks for each value.

    Args:
        values: List of values.

    Returns:
        List of functions, each returning its captured value.
    """
    callbacks = []
    for val in values:
        # Bug: late binding - all callbacks capture the same 'val'
        callbacks.append(lambda: val)
    return callbacks


def create_accumulators():
    """Create accumulator functions.

    Returns:
        List of functions, each accumulating to a different base.
    """
    accumulators = []
    for base in [10, 100, 1000]:
        # Bug: late binding
        def accumulator(x):
            return base + x
        accumulators.append(accumulator)
    return accumulators


# Test file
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