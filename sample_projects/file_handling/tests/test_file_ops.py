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