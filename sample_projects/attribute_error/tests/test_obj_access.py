"""Tests for the object attribute access functions."""

import pytest

from obj_access import User, Product, get_user_email, get_product_price, get_user_name


def test_get_user_email():
    """Getting user email works."""
    user = User("Alice", "alice@example.com")
    assert get_user_email(user) == "alice@example.com"


def test_get_product_price():
    """Getting product price works."""
    product = Product("Widget", 19.99)
    assert get_product_price(product) == 19.99


def test_get_user_name():
    """Getting name from object works."""
    user = User("Bob", "bob@example.com")
    assert get_user_name(user) == "Bob"

    product = Product("Gadget", 29.99)
    assert get_user_name(product) == "Gadget"