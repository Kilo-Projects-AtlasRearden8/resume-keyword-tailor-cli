"""Tests for keyword matching (pure local logic)."""

from __future__ import annotations

from resume_tailor.keyword import extract_keywords, match_keywords


def test_extract_keywords_drops_stopwords():
    keywords = extract_keywords("The Python developer knows AWS and SQL.")
    assert "Python" in keywords
    assert "AWS" in keywords
    assert "SQL" in keywords
    assert "The" not in keywords
    assert "and" not in keywords


def test_match_keywords_basic():
    resume = "Jane Doe. Python developer with SQL experience."
    jd = "We need Python, AWS, and Docker skills."
    analysis = match_keywords(resume, jd)
    assert "Python" in analysis.matched
    assert "AWS" in analysis.missing
    assert "Docker" in analysis.missing
    assert 0.0 < analysis.score < 1.0


def test_match_keywords_perfect_score():
    resume = "Python AWS Docker"
    jd = "Python AWS Docker"
    analysis = match_keywords(resume, jd)
    assert analysis.score == 1.0
    assert analysis.missing == []


def test_match_keywords_empty_jd():
    analysis = match_keywords("Python", "")
    assert analysis.score == 0.0
    assert analysis.matched == []
