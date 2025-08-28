import pytest
from generators.text_generator import _keywords

def test_keywords_basic():
    text = "The quick brown fox jumps over the lazy dog"
    keywords = _keywords(text)
    assert "quick" in keywords
    assert "dog" in keywords
    assert len(keywords) > 3

def test_keywords_empty():
    text = ""
    keywords = _keywords(text)
    assert keywords == []
