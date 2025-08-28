import pytest
from generators.text_generator import _score_sentence

def test_high_score_on_relevant_sentence():
    sentence = "AI is transforming education with personalized learning."
    prompt = "education"
    score = _score_sentence(sentence, prompt)
    assert score > 0.5   # should be relevant

def test_low_score_on_irrelevant_sentence():
    sentence = "The car engine requires regular oil changes."
    prompt = "education"
    score = _score_sentence(sentence, prompt)
    assert score < 0.5   # unrelated
