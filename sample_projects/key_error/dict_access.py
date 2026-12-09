"""KeyError sample project for FixPilot AI.

This project contains a KeyError bug when accessing a dictionary with a missing key.
"""


def get_config_value(config, key):
    """Get a value from a configuration dictionary.

    Args:
        config: A dictionary of configuration values.
        key: The key to look up.

    Returns:
        The value associated with the key.

    Raises:
        KeyError: If the key is not found.
    """
    # Bug: no default handling - will raise KeyError for missing keys
    return config[key]


def get_nested_value(data, *keys):
    """Get a nested value from a dictionary.

    Args:
        data: A nested dictionary.
        keys: Sequence of keys to traverse.

    Returns:
        The nested value.
    """
    # Bug: no error handling for missing intermediate keys
    for key in keys:
        data = data[key]
    return data


def get_user_role(users, username):
    """Get the role of a user.

    Args:
        users: Dictionary mapping usernames to user info dicts.
        username: The username to look up.

    Returns:
        The user's role string.
    """
    # Bug: assumes user exists and has 'role' key
    return users[username]["role"]


# Test file
"""Tests for the dictionary access functions."""
import pytest

from dict_access import get_config_value, get_nested_value, get_user_role


def test_get_config_value_exists():
    """Existing key returns the correct value."""
    config = {"host": "localhost", "port": 8080}
    assert get_config_value(config, "host") == "localhost"
    assert get_config_value(config, "port") == 8080


def test_get_nested_value():
    """Nested dictionary access works."""
    data = {"user": {"profile": {"name": "Alice"}}}
    assert get_nested_value(data, "user", "profile", "name") == "Alice"


def test_get_user_role():
    """Getting user role works."""
    users = {
        "alice": {"role": "admin", "email": "alice@example.com"},
        "bob": {"role": "user", "email": "bob@example.com"},
    }
    assert get_user_role(users, "alice") == "admin"
    assert get_user_role(users, "bob") == "user"