import pytest

from app.utils.text_extraction import extract_text, UnsupportedFileTypeError


def test_extract_plain_text():
    raw = b"Hello world, this is a test document."
    result = extract_text("notes.txt", "text/plain", raw)
    assert "Hello world" in result


def test_unsupported_type_raises():
    with pytest.raises(UnsupportedFileTypeError):
        extract_text("archive.zip", "application/zip", b"PK\x03\x04")
