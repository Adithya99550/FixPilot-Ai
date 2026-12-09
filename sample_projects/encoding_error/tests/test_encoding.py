"""Tests for the encoding functions."""

import pytest
import tempfile
import os

from encoding import read_text_file, write_text_file, decode_bytes, encode_string, read_binary_file


def test_read_text_file(tmp_path):
    """Reading text file works."""
    file_path = tmp_path / "test.txt"
    file_path.write_text("Hello, World!", encoding="utf-8")

    assert read_text_file(file_path) == "Hello, World!"


def test_write_text_file(tmp_path):
    """Writing text file works."""
    file_path = tmp_path / "output.txt"

    assert write_text_file(file_path, "Test content") is True
    assert file_path.read_text(encoding="utf-8") == "Test content"


def test_decode_bytes():
    """Decoding bytes works."""
    data = "Hello".encode("utf-8")
    assert decode_bytes(data) == "Hello"

    # Test with different encoding
    data = "Café".encode("latin-1")
    assert decode_bytes(data, encoding="latin-1") == "Café"


def test_encode_string():
    """Encoding string works."""
    assert encode_string("Hello") == b"Hello"
    assert encode_string("Café", encoding="latin-1") == b"Caf\xe9"


def test_read_binary_file(tmp_path):
    """Reading binary file works."""
    file_path = tmp_path / "binary.dat"
    file_path.write_bytes(b"\x00\x01\x02\x03")

    result = read_binary_file(file_path)
    assert result == b"\x00\x01\x02\x03"
    assert isinstance(result, bytes)