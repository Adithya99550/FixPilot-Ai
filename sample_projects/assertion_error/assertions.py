"""AssertionError sample project for FixPilot AI.

This project contains AssertionError bugs.
"""


def validate_age(age):
    """Validate that age is a positive integer.

    Args:
        age: The age to validate.

    Returns:
        True if valid.

    Raises:
        AssertionError: If age is invalid.
    """
    # Bug: assertion condition is wrong - allows negative ages
    assert age >= 0, "Age must be positive"
    return True


def validate_email(email):
    """Validate email format.

    Args:
        email: The email string.

    Returns:
        True if valid.

    Raises:
        AssertionError: If email is invalid.
    """
    # Bug: assertion is too permissive - allows invalid emails
    assert "@" in email, "Email must contain @"
    return True


def validate_password(password):
    """Validate password strength.

    Args:
        password: The password string.

    Returns:
        True if valid.

    Raises:
        AssertionError: If password is weak.
    """
    # Bug: doesn't check for uppercase, numbers, special chars
    assert len(password) >= 8, "Password must be at least 8 characters"
    return True


def divide_numbers(a, b):
    """Divide two numbers with validation.

    Args:
        a: Numerator.
        b: Denominator.

    Returns:
        The result of division.

    Raises:
        AssertionError: If b is zero.
    """
    # Bug: assertion message doesn't include the actual values
    assert b != 0, "Cannot divide by zero"
    return a / b


def process_list(items):
    """Process a list with validation.

    Args:
        items: A list of items.

    Returns:
        The processed list.

    Raises:
        AssertionError: If list is empty.
    """
    # Bug: assertion doesn't check for None
    assert len(items) > 0, "List cannot be empty"
    return [x * 2 for x in items]


def check_range(value, min_val, max_val):
    """Check if value is in range.

    Args:
        value: The value to check.
        min_val: Minimum allowed value.
        max_val: Maximum allowed value.

    Returns:
        True if in range.

    Raises:
        AssertionError: If value is out of range.
    """
    # Bug: uses wrong comparison - should be min_val <= value <= max_val
    assert value > min_val and value < max_val, f"Value {value} out of range [{min_val}, {max_val}]"
    return True


def assert_user_permissions(user, required_role):
    """Assert user has required permissions.

    Args:
        user: User object with 'role' attribute.
        required_role: The required role.

    Returns:
        True if authorized.

    Raises:
        AssertionError: If user lacks permission.
    """
    # Bug: doesn't handle missing role attribute, wrong comparison
    assert user.role == required_role, f"User requires {required_role} role"
    return True
