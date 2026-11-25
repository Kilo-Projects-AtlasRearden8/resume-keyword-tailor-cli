"""Command-line interface for the resume keyword tailor."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from .client import LLMClientError, OpenAICompatibleClient
from .tailor import Tailor, write_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume-tailor",
        description=(
            "Tailor a resume to a job description using a configurable "
            "OpenAI-compatible endpoint (default Ollama). Produces local "
            "JSON output with keyword matching. No API keys required."
        ),
    )
    parser.add_argument(
        "--resume", required=True, help="Path to the resume text file."
    )
    parser.add_argument(
        "--job-description",
        required=True,
        help="Path to the job description text file.",
    )
    parser.add_argument(
        "--output",
        default="tailored_resume.json",
        help="Path for the local JSON output (default: tailored_resume.json).",
    )
    parser.add_argument(
        "--base-url",
        default="http://localhost:11434/v1",
        help="OpenAI-compatible base URL (default: http://localhost:11434/v1).",
    )
    parser.add_argument(
        "--model",
        default="llama3.2",
        help="Model name passed to the endpoint (default: llama3.2).",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.3,
        help="Sampling temperature (default: 0.3).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Maximum tokens for the LLM response (default: endpoint default).",
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help="Fail with an error if the LLM is unavailable instead of using "
        "local keyword-only output.",
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Skip the LLM entirely and produce a keyword-only local output.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress informational console output.",
    )
    return parser


def _read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        resume = _read_text(args.resume)
        job_description = _read_text(args.job_description)
    except OSError as exc:
        print(f"error: cannot read input file: {exc}", file=sys.stderr)
        return 1

    client: Optional[OpenAICompatibleClient] = None
    if not args.no_llm:
        client = OpenAICompatibleClient(base_url=args.base_url, model=args.model)

    tailor = Tailor(client=client, use_fallback=not args.no_fallback)

    try:
        result = tailor.tailor(
            resume=resume,
            job_description=job_description,
            model=args.model,
            base_url=args.base_url,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
        )
    except LLMClientError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    write_json(args.output, result)

    if not args.quiet:
        k = result.keywords
        print(f"wrote {args.output}")
        print(f"model: {result.model}  base_url: {result.base_url}")
        print(f"keywords matched: {len(k.matched)}/{len(k.matched) + len(k.missing)}  score: {k.score}")
        if k.missing:
            print(f"missing keywords: {', '.join(k.missing[:10])}"
                  f"{' ...' if len(k.missing) > 10 else ''}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
