"""Encoding error sample project for FixPilot AI.

This project contains encoding/decoding bugs.
"""


def read_text_file(filepath, encoding="utf-8"):
    """Read a text file with the specified encoding.

    Args:
        filepath: Path to the file.
        encoding: The encoding to use.

    Returns:
        The file content as a string.
    """
    # Bug: doesn't handle encoding errors
    with open(filepath, "r", encoding=encoding) as f:
        return f.read()


def write_text_file(filepath, content, encoding="utf-8"):
    """Write text to a file with the specified encoding.

    Args:
        filepath: Path to the file.
        content: Content to write.
        encoding: The encoding to use.

    Returns:
        True if successful.
    """
    # Bug: doesn't handle encoding errors
    with open(filepath, "w", encoding=encoding) as f:
        f.write(content)
    return True


def decode_bytes(data, encoding="utf-8"):
    """Decode bytes to string.

    Args:
        data: Bytes to decode.
        encoding: The encoding to use.

    Returns:
        Decoded string.
    """
    # Bug: doesn't handle decoding errors
    return data.decode(encoding)


def encode_string(text, encoding="utf-8"):
    """Encode string to bytes.

    Args:
        text: String to encode.
        encoding: The encoding to use.

    Returns:
        Encoded bytes.
    """
    # Bug: doesn't handle encoding errors
    return text.encode(encoding)


def read_binary_file(filepath):
    """Read a binary file.

    Args:
        filepath: Path to the file.

    Returns:
        The file content as bytes.
    """
    # Bug: opens in text mode instead of binary mode
    with open(filepath, "r") as f:
        return f.read()


# Test file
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