import pytest
from all_errors import divide_by_zero, add_strings_and_ints

def test_divide_by_zero():
    # This will fail
    assert divide_by_zero() == 0

def test_add_types():
    # This will raise TypeError
    assert add_strings_and_ints("1", 2) == "12"
