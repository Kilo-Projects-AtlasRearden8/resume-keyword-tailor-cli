"""Tailor orchestration: keyword analysis + LLM rewrite + local JSON output."""

from __future__ import annotations

from typing import Optional

from .client import LLMClientError, OpenAICompatibleClient
from .keyword import extract_keywords, match_keywords
from .models import KeywordAnalysis, TailorResult


SYSTEM_PROMPT = (
    "You are a professional resume writer. Rewrite the user's resume to better "
    "match the target job description. Incorporate keywords from the job "
    "description naturally, keep all facts truthful (do not invent experience), "
    "preserve the resume's structure and tone, and return only the rewritten "
    "resume text with no extra commentary."
)


def build_prompt(resume: str, job_description: str, keywords: KeywordAnalysis) -> list[dict[str, str]]:
    missing = ", ".join(keywords.missing[:25]) if keywords.missing else "none"
    matched = ", ".join(keywords.matched[:25]) if keywords.matched else "none"
    user = (
        "TARGET JOB DESCRIPTION:\n"
        f"{job_description}\n\n"
        "CURRENT RESUME:\n"
        f"{resume}\n\n"
        f"KEYWORDS ALREADY IN RESUME: {matched}\n"
        f"KEYWORDS MISSING FROM RESUME (weave these in naturally): {missing}\n\n"
        "Rewrite the resume to better target this job description. Return only "
        "the rewritten resume text."
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def keyword_only_tailor(resume: str, keywords: KeywordAnalysis) -> str:
    """Fallback tailored resume produced locally when no LLM is available.

    Appends a keyword section drawn from missing job-description keywords so
    the resume remains useful offline. No network, no keys, no invented facts.
    """
    lines = [resume.rstrip(), "", "## Targeted Keywords", ""]
    if keywords.missing:
        lines.append("The following keywords from the job description were not "
                     "found in the resume and should be addressed where "
                     "accurate:")
        lines.append("")
        lines.append(", ".join(keywords.missing))
    else:
        lines.append("The resume already covers the job-description keywords.")
    return "\n".join(lines)


class Tailor:
    """Coordinate keyword matching, LLM rewriting, and JSON output."""

    def __init__(
        self,
        client: Optional[OpenAICompatibleClient] = None,
        use_fallback: bool = True,
    ) -> None:
        self.client = client
        self.use_fallback = use_fallback

    def tailor(
        self,
        resume: str,
        job_description: str,
        model: str,
        base_url: str,
        temperature: float = 0.3,
        max_tokens: int | None = None,
    ) -> TailorResult:
        keywords = match_keywords(resume, job_description)

        tailored: str
        if self.client is not None:
            try:
                messages = build_prompt(resume, job_description, keywords)
                tailored = self.client.chat(
                    messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
            except LLMClientError:
                if self.use_fallback:
                    tailored = keyword_only_tailor(resume, keywords)
                else:
                    raise
        elif self.use_fallback:
            tailored = keyword_only_tailor(resume, keywords)
        else:
            raise LLMClientError("No LLM client configured and fallback disabled")

        client_for_output = self.client or OpenAICompatibleClient(
            base_url=base_url, model=model
        )
        return TailorResult(
            resume=resume,
            job_description=job_description,
            keywords=keywords,
            tailored_resume=tailored,
            model=model,
            base_url=base_url,
        )


def write_json(path: str, result: TailorResult) -> None:
    """Write ``result`` as JSON to ``path`` (local output, no network)."""
    import json

    with open(path, "w", encoding="utf-8") as handle:
        json.dump(result.to_dict(), handle, indent=2, ensure_ascii=False)
        handle.write("\n")
