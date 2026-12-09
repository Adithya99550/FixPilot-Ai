"""Logic bug sample project for FixPilot AI.

This project contains various logic bugs.
"""


def is_leap_year(year):
    """Check if a year is a leap year.

    Args:
        year: The year to check.

    Returns:
        True if leap year, False otherwise.
    """
    # Bug: missing century rule - years divisible by 100 are NOT leap years
    # unless also divisible by 400
    return year % 4 == 0


def is_prime(n):
    """Check if a number is prime.

    Args:
        n: The number to check.

    Returns:
        True if prime, False otherwise.
    """
    # Bug: considers 1 as prime, doesn't handle negative numbers
    if n <= 1:
        return True  # Wrong: 1 and negatives are not prime
    for i in range(2, n):
        if n % i == 0:
            return False
    return True


def fizzbuzz(n):
    """Return FizzBuzz string for a number.

    Args:
        n: The number.

    Returns:
        "Fizz" if divisible by 3, "Buzz" if by 5, "FizzBuzz" if both.
    """
    # Bug: checks for 3 and 5 separately, so 15 returns "Fizz" then "Buzz" instead of "FizzBuzz"
    result = ""
    if n % 3 == 0:
        result = "Fizz"
    if n % 5 == 0:
        result = "Buzz"
    if n % 3 == 0 and n % 5 == 0:
        result = "FizzBuzz"
    return result


def max_of_three(a, b, c):
    """Return the maximum of three numbers.

    Args:
        a, b, c: Three numbers.

    Returns:
        The largest number.
    """
    # Bug: only compares a with b, ignores c
    if a > b:
        return a
    return b


def grade_score(score):
    """Convert a numeric score to a letter grade.

    Args:
        score: A score from 0-100.

    Returns:
        Letter grade (A, B, C, D, F).
    """
    # Bug: boundary conditions are wrong
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    # Missing: scores below 60 should return "F"
    return "A"  # Bug: defaults to A instead of F


def is_palindrome(s):
    """Check if a string is a palindrome.

    Args:
        s: The string to check.

    Returns:
        True if palindrome, False otherwise.
    """
    # Bug: doesn't handle case sensitivity or spaces
    return s == s[::-1]


def calculate_discount(price, discount_percent):
    """Calculate the discounted price.

    Args:
        price: Original price.
        discount_percent: Discount percentage (e.g., 20 for 20%).

    Returns:
        The price after discount.
    """
    # Bug: calculates discount incorrectly
    discount = price * discount_percent  # Should be price * discount_percent / 100
    return price - discount


# Test file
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