"""Data models for the resume keyword tailor CLI."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class KeywordMatch:
    keyword: str
    in_resume: bool
    in_job_description: bool


@dataclass
class KeywordAnalysis:
    matched: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    resume_only: list[str] = field(default_factory=list)
    score: float = 0.0


@dataclass
class TailorResult:
    resume: str
    job_description: str
    keywords: KeywordAnalysis
    tailored_resume: str
    model: str
    base_url: str
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "resume": self.resume,
            "job_description": self.job_description,
            "keywords": {
                "matched": self.keywords.matched,
                "missing": self.keywords.missing,
                "resume_only": self.keywords.resume_only,
                "score": self.keywords.score,
            },
            "tailored_resume": self.tailored_resume,
            "model": self.model,
            "base_url": self.base_url,
            "created_at": self.created_at,
        }
