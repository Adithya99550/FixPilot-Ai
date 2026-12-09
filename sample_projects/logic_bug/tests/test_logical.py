"""Tests for the logic functions."""

import pytest

from logical import is_leap_year, is_prime, fizzbuzz, max_of_three, grade_score, is_palindrome, calculate_discount


def test_is_leap_year():
    """Leap year check works."""
    assert is_leap_year(2020) is True   # Divisible by 4
    assert is_leap_year(2024) is True
    assert is_leap_year(2000) is True   # Divisible by 400
    assert is_leap_year(1900) is False  # Divisible by 100 but not 400
    assert is_leap_year(2021) is False
    assert is_leap_year(2022) is False
    assert is_leap_year(2023) is False


def test_is_prime():
    """Prime check works."""
    assert is_prime(2) is True
    assert is_prime(3) is True
    assert is_prime(5) is True
    assert is_prime(7) is True
    assert is_prime(11) is True
    assert is_prime(1) is False
    assert is_prime(0) is False
    assert is_prime(-5) is False
    assert is_prime(4) is False
    assert is_prime(9) is False


def test_fizzbuzz():
    """FizzBuzz works."""
    assert fizzbuzz(1) == "1"
    assert fizzbuzz(3) == "Fizz"
    assert fizzbuzz(5) == "Buzz"
    assert fizzbuzz(15) == "FizzBuzz"
    assert fizzbuzz(30) == "FizzBuzz"


def test_max_of_three():
    """Max of three works."""
    assert max_of_three(1, 2, 3) == 3
    assert max_of_three(10, 5, 8) == 10
    assert max_of_three(-1, -5, -3) == -1
    assert max_of_three(7, 7, 7) == 7


def test_grade_score():
    """Grade scoring works."""
    assert grade_score(95) == "A"
    assert grade_score(85) == "B"
    assert grade_score(75) == "C"
    assert grade_score(65) == "D"
    assert grade_score(55) == "F"
    assert grade_score(0) == "F"
    assert grade_score(100) == "A"


def test_is_palindrome():
    """Palindrome check works."""
    assert is_palindrome("racecar") is True
    assert is_palindrome("hello") is False
    assert is_palindrome("A man a plan a canal Panama") is True  # Case/space insensitive
    assert is_palindrome("") is True


def test_calculate_discount():
    """Discount calculation works."""
    assert calculate_discount(100, 20) == 80
    assert calculate_discount(50, 10) == 45
    assert calculate_discount(200, 50) == 100
    assert calculate_discount(100, 0) == 100