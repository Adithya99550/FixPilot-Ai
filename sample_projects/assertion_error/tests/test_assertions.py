"""Tests for the assertion functions."""

import pytest

from assertions import validate_age, validate_email, validate_password, divide_numbers, process_list, check_range, assert_user_permissions


class MockUser:
    def __init__(self, role):
        self.role = role


def test_validate_age():
    """Age validation works."""
    assert validate_age(25) is True
    assert validate_age(0) is True  # 0 is valid for age

    with pytest.raises(AssertionError):
        validate_age(-1)
    with pytest.raises(AssertionError):
        validate_age(-100)


def test_validate_email():
    """Email validation works."""
    assert validate_email("user@example.com") is True
    assert validate_email("test@domain.org") is True

    with pytest.raises(AssertionError):
        validate_email("invalid-email")
    with pytest.raises(AssertionError):
        validate_email("no-at-sign.com")


def test_validate_password():
    """Password validation works."""
    assert validate_password("StrongPass123!") is True
    assert validate_password("MySecure123") is True

    with pytest.raises(AssertionError):
        validate_password("weak")
    with pytest.raises(AssertionError):
        validate_password("short")


def test_divide_numbers():
    """Division with validation works."""
    assert divide_numbers(10, 2) == 5
    assert divide_numbers(7, 2) == 3.5

    with pytest.raises(AssertionError) as exc_info:
        divide_numbers(10, 0)
    assert "zero" in str(exc_info.value).lower()


def test_process_list():
    """List processing works."""
    assert process_list([1, 2, 3]) == [2, 4, 6]
    assert process_list([0]) == [0]

    with pytest.raises(AssertionError):
        process_list([])

    # Should also handle None
    with pytest.raises(AssertionError):
        process_list(None)


def test_check_range():
    """Range checking works."""
    assert check_range(5, 0, 10) is True
    assert check_range(0, 0, 10) is True  # Boundary
    assert check_range(10, 0, 10) is True  # Boundary

    with pytest.raises(AssertionError):
        check_range(-1, 0, 10)
    with pytest.raises(AssertionError):
        check_range(11, 0, 10)


def test_assert_user_permissions():
    """User permissions check works."""
    admin = MockUser("admin")
    user = MockUser("user")

    assert assert_user_permissions(admin, "admin") is True
    assert assert_user_permissions(user, "user") is True

    with pytest.raises(AssertionError):
        assert_user_permissions(user, "admin")

    # Should handle missing role
    no_role = MockUser(None)
    with pytest.raises(AssertionError):
        assert_user_permissions(no_role, "admin")