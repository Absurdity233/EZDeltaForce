"""Tests for OCR text normalization (no easyocr dependency)."""

from ezdf.vision.normalize import parse_int


def test_strips_commas():
    assert parse_int("12,345") == 12345


def test_strips_decimals():
    assert parse_int("1.234") == 1234


def test_g_to_9():
    assert parse_int("9g") == 99


def test_o_to_0():
    assert parse_int("1O00") == 1000


def test_empty():
    assert parse_int("") is None
    assert parse_int(None) is None


def test_non_numeric():
    assert parse_int("abc") is None


def test_mixed_garbage():
    assert parse_int("1,2g3 ") == 1293
