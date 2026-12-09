"""File handling sample project for FixPilot AI.

This project contains file handling bugs.
"""


def read_file_content(filepath):
    """Read the content of a file.

    Args:
        filepath: Path to the file.

    Returns:
        The file content as a string.
    """
    # Bug: file not closed properly (no context manager)
    f = open(filepath, "r")
    content = f.read()
    # Missing f.close()
    return content


def write_file_content(filepath, content):
    """Write content to a file.

    Args:
        filepath: Path to the file.
        content: Content to write.

    Returns:
        True if successful.
    """
    # Bug: file not closed properly
    f = open(filepath, "w")
    f.write(content)
    # Missing f.close()
    return True


def append_to_file(filepath, line):
    """Append a line to a file.

    Args:
        filepath: Path to the file.
        line: Line to append.

    Returns:
        True if successful.
    """
    # Bug: opens in write mode instead of append mode
    f = open(filepath, "w")
    f.write(line + "\n")
    # Missing f.close()
    return True


def read_first_line(filepath):
    """Read the first line of a file.

    Args:
        filepath: Path to the file.

    Returns:
        The first line.
    """
    # Bug: reads entire file instead of first line
    with open(filepath, "r") as f:
        return f.read()


def read_lines_count(filepath):
    """Count the number of lines in a file.

    Args:
        filepath: Path to the file.

    Returns:
        Number of lines.
    """
    # Bug: doesn't strip newlines, counts empty file as 1 line
    with open(filepath, "r") as f:
        lines = f.readlines()
    return len(lines)


# Test file
"""Tests for the file handling functions."""
import pytest
import tempfile
import os

from file_ops import read_file_content, write_file_content, append_to_file, read_first_line, read_lines_count


def test_read_file_content():
    """Reading file content works."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("Hello, World!")
        temp_path = f.name
    try:
        assert read_file_content(temp_path) == "Hello, World!"
    finally:
        os.unlink(temp_path)


def test_write_file_content():
    """Writing file content works."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        temp_path = f.name
    try:
        assert write_file_content(temp_path, "Test content") is True
        with open(temp_path, "r") as f:
            assert f.read() == "Test content"
    finally:
        os.unlink(temp_path)


def test_append_to_file():
    """Appending to file works."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("Line 1\n")
        temp_path = f.name
    try:
        assert append_to_file(temp_path, "Line 2") is True
        with open(temp_path, "r") as f:
            assert f.read() == "Line 1\nLine 2\n"
    finally:
        os.unlink(temp_path)


def test_read_first_line():
    """Reading first line works."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("First line\nSecond line\nThird line")
        temp_path = f.name
    try:
        assert read_first_line(temp_path) == "First line"
    finally:
        os.unlink(temp_path)


def test_read_lines_count():
    """Counting lines works."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("Line 1\nLine 2\nLine 3")
        temp_path = f.name
    try:
        assert read_lines_count(temp_path) == 3
    finally:
        os.unlink(temp_path)