"""Exception chaining sample project for FixPilot AI.

This project contains exception chaining bugs.
"""


def read_config(filepath):
    """Read a configuration file.

    Args:
        filepath: Path to the config file.

    Returns:
        The parsed configuration.

    Raises:
        FileNotFoundError: If the file doesn't exist.
        ValueError: If the file format is invalid.
    """
    try:
        with open(filepath, "r") as f:
            content = f.read()
    except FileNotFoundError:
        # Bug: raises a new exception without chaining the original
        raise ValueError("Config file not found")

    try:
        # Simulated parsing
        if "invalid" in content:
            raise ValueError("Invalid format")
        return {"data": content}
    except ValueError:
        # Bug: loses the original exception context
        raise ValueError("Failed to parse config")


def connect_database(url):
    """Connect to a database.

    Args:
        url: Database connection URL.

    Returns:
        A connection object.

    Raises:
        ConnectionError: If connection fails.
    """
    try:
        # Simulated connection
        if "invalid" in url:
            raise ConnectionError("Invalid URL format")
        return {"connected": True, "url": url}
    except ConnectionError as e:
        # Bug: uses 'raise ... from None' which suppresses the original exception
        raise RuntimeError("Database connection failed") from None


def process_order(order_id):
    """Process an order.

    Args:
        order_id: The order ID.

    Returns:
        The processed order result.

    Raises:
        KeyError: If order not found.
        ValueError: If order is invalid.
    """
    orders = {"123": {"id": "123", "total": 100}, "456": {"id": "456", "total": 200}}

    try:
        order = orders[order_id]
    except KeyError:
        # Bug: raises a different exception type without chaining
        raise ValueError(f"Order {order_id} not found")

    try:
        if order["total"] <= 0:
            raise ValueError("Invalid order total")
    except ValueError as e:
        # Bug: wraps exception but doesn't chain properly
        raise ValueError("Order validation failed") from e


def safe_divide(a, b):
    """Safely divide two numbers.

    Args:
        a: Numerator.
        b: Denominator.

    Returns:
        The result of division.

    Raises:
        ZeroDivisionError: If b is zero.
    """
    try:
        return a / b
    except ZeroDivisionError:
        # Bug: raises a generic Exception instead of preserving ZeroDivisionError
        raise Exception("Division by zero is not allowed")


# Test file
"""Tests for the exception chaining functions."""
import pytest

from exceptions import read_config, connect_database, process_order, safe_divide


def test_read_config_not_found(tmp_path):
    """Reading non-existent config raises proper error."""
    with pytest.raises(ValueError) as exc_info:
        read_config(tmp_path / "nonexistent.conf")
    # Should have original FileNotFoundError in __cause__
    assert exc_info.value.__cause__ is not None


def test_read_config_invalid_format(tmp_path):
    """Reading invalid config raises proper error."""
    config_file = tmp_path / "config.conf"
    config_file.write_text("invalid content")

    with pytest.raises(ValueError) as exc_info:
        read_config(config_file)
    # Should chain the original ValueError
    assert exc_info.value.__cause__ is not None


def test_connect_database_invalid_url():
    """Connecting with invalid URL raises proper error."""
    with pytest.raises(RuntimeError) as exc_info:
        connect_database("invalid://url")
    # Should preserve the original ConnectionError
    assert exc_info.value.__cause__ is not None


def test_process_order_not_found():
    """Processing non-existent order raises proper error."""
    with pytest.raises(ValueError) as exc_info:
        process_order("999")
    # Should chain the original KeyError
    assert exc_info.value.__cause__ is not None
    assert isinstance(exc_info.value.__cause__, KeyError)


def test_process_order_invalid_total():
    """Processing order with invalid total raises proper error."""
    with pytest.raises(ValueError) as exc_info:
        process_order("123")  # This has total 100, should pass
    # Actually, let's test with a modified order...
    # The bug is in the chaining, not the logic


def test_safe_divide_zero():
    """Dividing by zero raises proper error."""
    with pytest.raises(ZeroDivisionError):
        safe_divide(10, 0)
    # Should preserve ZeroDivisionError, not raise generic Exception