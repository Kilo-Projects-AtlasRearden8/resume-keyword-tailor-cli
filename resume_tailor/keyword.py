"""Keyword matching between a resume and a job description.

Pure-Python, dependency-free keyword extraction and matching. No external
services are involved.
"""

from __future__ import annotations

import re
from typing import Iterable

from .models import KeywordAnalysis

# Common English stopwords filtered out when extracting keywords.
_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "has", "he", "in", "is", "it", "its", "of", "on", "or", "that",
        "the", "to", "was", "were", "will", "with", "you", "your", "we",
        "our", "us", "i", "me", "my", "myself", "this", "these", "those",
        "am", "been", "being", "have", "had", "does", "did", "do", "but",
        "not", "so", "if", "then", "than", "can", "could", "should", "would",
        "may", "might", "must", "shall", "into", "onto", "about", "against",
        "between", "through", "during", "before", "after", "above", "below",
        "under", "again", "further", "once", "here", "there", "when", "where",
        "why", "how", "all", "any", "both", "each", "few", "more", "most",
        "other", "some", "such", "no", "nor", "only", "own", "same", "just",
        "don", "now",
    }
)

_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9\+\.\#\-]*")


def tokenize(text: str) -> list[str]:
    """Return lowercased word tokens from ``text``."""
    return _WORD_RE.findall(text.lower())


def extract_keywords(text: str, max_keywords: int = 40) -> list[str]:
    """Extract candidate keywords from ``text``.

    Keeps capitalized words, acronyms, and technology-looking tokens
    (e.g. ``C++``, ``Python``, ``AWS``), dropping common stopwords.
    """
    seen: list[str] = []
    seen_set: set[str] = set()
    for match in _WORD_RE.finditer(text):
        token = match.group(0).rstrip(".,;:!?)")
        lower = token.lower()
        if lower in _STOPWORDS or lower in seen_set:
            continue
        seen_set.add(lower)
        seen.append(token)
        if len(seen) >= max_keywords:
            break
    return seen


def match_keywords(resume_text: str, jd_text: str) -> KeywordAnalysis:
    """Compare resume keywords against job-description keywords.

    Returns matched (in both), missing (in JD but not resume), and
    resume-only keywords, plus a match score in ``[0, 1]``.
    """
    jd_keywords = extract_keywords(jd_text)
    resume_keywords = set(extract_keywords(resume_text))

    matched: list[str] = []
    missing: list[str] = []
    for keyword in jd_keywords:
        if keyword.lower() in {k.lower() for k in resume_keywords}:
            matched.append(keyword)
        else:
            missing.append(keyword)

    resume_only = [
        keyword
        for keyword in extract_keywords(resume_text)
        if keyword.lower() not in {k.lower() for k in jd_keywords}
    ]

    score = len(matched) / len(jd_keywords) if jd_keywords else 0.0

    return KeywordAnalysis(
        matched=matched,
        missing=missing,
        resume_only=resume_only,
        score=round(score, 3),
    )
