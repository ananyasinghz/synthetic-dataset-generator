import pytest
from generators.text_generator import _is_duplicate

def test_duplicates_detected():
    s1 = "AI improves healthcare with better diagnosis."
    s2 = "Healthcare benefits from AI with improved diagnosis."
    assert _is_duplicate(s1, s2)

def test_non_duplicates():
    s1 = "AI in education enables personalization."
    s2 = "Renewable energy is crucial for sustainability."
    assert not _is_duplicate(s1, s2)
