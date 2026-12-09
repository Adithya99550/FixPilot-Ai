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