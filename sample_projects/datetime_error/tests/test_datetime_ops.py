"""Tests for the datetime functions."""

import pytest
from datetime import datetime, timezone, timedelta

from datetime_ops import parse_date, format_date, add_days, get_timezone_offset, is_weekend, days_between, parse_iso_date


def test_parse_date():
    """Parsing date works."""
    dt = parse_date("2024-01-15")
    assert dt == datetime(2024, 1, 15)

    dt = parse_date("15/01/2024", "%d/%m/%Y")
    assert dt == datetime(2024, 1, 15)


def test_format_date():
    """Formatting date works."""
    dt = datetime(2024, 1, 15, 10, 30)
    assert format_date(dt) == "2024-01-15"
    assert format_date(dt, "%d/%m/%Y %H:%M") == "15/01/2024 10:30"


def test_add_days():
    """Adding days works."""
    dt = datetime(2024, 1, 15)
    result = add_days(dt, 10)
    assert result == datetime(2024, 1, 25)

    result = add_days(dt, -5)
    assert result == datetime(2024, 1, 10)


def test_get_timezone_offset():
    """Getting timezone offset works."""
    dt = datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc)
    offset = get_timezone_offset(dt)
    assert offset == timedelta(0)

    dt = datetime(2024, 1, 15, 10, 30, tzinfo=timezone(timedelta(hours=5)))
    offset = get_timezone_offset(dt)
    assert offset == timedelta(hours=5)


def test_is_weekend():
    """Weekend check works."""
    # Saturday
    sat = datetime(2024, 1, 13)  # 2024-01-13 is a Saturday
    assert is_weekend(sat) is True

    # Sunday
    sun = datetime(2024, 1, 14)
    assert is_weekend(sun) is True

    # Monday
    mon = datetime(2024, 1, 15)
    assert is_weekend(mon) is False


def test_days_between():
    """Days between works."""
    start = datetime(2024, 1, 1)
    end = datetime(2024, 1, 11)
    assert days_between(start, end) == 10

    # Reverse order should give negative
    assert days_between(end, start) == -10


def test_parse_iso_date():
    """Parsing ISO date works."""
    dt = parse_iso_date("2024-01-15T10:30:00")
    assert dt == datetime(2024, 1, 15, 10, 30)

    dt = parse_iso_date("2024-01-15")
    assert dt == datetime(2024, 1, 15)