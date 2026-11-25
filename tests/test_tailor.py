"""Tests for the tailor orchestration and JSON output."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from resume_tailor.client import LLMClientError
from resume_tailor.tailor import Tailor, keyword_only_tailor, write_json


def test_tailor_uses_llm(mock_endpoint, client, sample_resume, sample_job_description):
    tailor = Tailor(client=client)
    result = tailor.tailor(
        resume=sample_resume,
        job_description=sample_job_description,
        model="test-model",
        base_url=mock_endpoint,
    )
    assert "Senior Software Engineer" in result.tailored_resume
    assert result.model == "test-model"
    assert result.base_url == mock_endpoint
    assert "Python" in result.keywords.matched
    assert "AWS" in result.keywords.missing


def test_tailor_requires_keyword_analysis(sample_resume, sample_job_description):
    tailor = Tailor(client=None, use_fallback=True)
    result = tailor.tailor(
        resume=sample_resume,
        job_description=sample_job_description,
        model="llama3.2",
        base_url="http://localhost:11434/v1",
    )
    assert result.tailored_resume.startswith(sample_resume.rstrip())
    assert "Targeted Keywords" in result.tailored_resume
    assert "AWS" in result.keywords.missing


def test_tailor_no_client_no_fallback_raises(sample_resume, sample_job_description):
    tailor = Tailor(client=None, use_fallback=False)
    with pytest.raises(LLMClientError):
        tailor.tailor(
            resume=sample_resume,
            job_description=sample_job_description,
            model="llama3.2",
            base_url="http://localhost:11434/v1",
        )


def test_keyword_only_tailor_mentions_missing(sample_resume, sample_job_description):
    from resume_tailor.keyword import match_keywords

    keywords = match_keywords(sample_resume, sample_job_description)
    output = keyword_only_tailor(sample_resume, keywords)
    assert sample_resume.rstrip() in output
    assert "AWS" in output


def test_write_json_round_trip(tmp_path, sample_resume, sample_job_description):
    from resume_tailor.models import KeywordAnalysis, TailorResult

    result = TailorResult(
        resume=sample_resume,
        job_description=sample_job_description,
        keywords=KeywordAnalysis(matched=["Python"], missing=["AWS"], score=0.5),
        tailored_resume="tailored",
        model="m",
        base_url="http://x/v1",
    )
    out = tmp_path / "out.json"
    write_json(str(out), result)
    data = json.loads(out.read_text())
    assert data["tailored_resume"] == "tailored"
    assert data["keywords"]["score"] == 0.5
    assert data["keywords"]["matched"] == ["Python"]
    assert data["keywords"]["missing"] == ["AWS"]
    assert "created_at" in data
