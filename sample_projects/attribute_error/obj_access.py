"""AttributeError sample project for FixPilot AI.

This project contains an AttributeError bug when accessing a non-existent attribute.
"""


class User:
    """A simple user class."""

    def __init__(self, name, email):
        self.name = name
        self.email = email


class Product:
    """A simple product class."""

    def __init__(self, name, price):
        self.name = name
        self.price = price


def get_user_email(user):
    """Get the email of a user.

    Args:
        user: A User object.

    Returns:
        The user's email address.
    """
    # Bug: accesses 'email_address' instead of 'email'
    return user.email_address


def get_product_price(product):
    """Get the price of a product.

    Args:
        product: A Product object.

    Returns:
        The product's price.
    """
    # Bug: accesses 'cost' instead of 'price'
    return product.cost


def get_user_name(obj):
    """Get the name attribute from any object.

    Args:
        obj: An object with a 'name' attribute.

    Returns:
        The name attribute value.
    """
    # Bug: no check that attribute exists
    return obj.name


# Test file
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