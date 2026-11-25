# STATUS

## What was built

`resume-keyword-tailor-cli` — a local-first Python CLI that tailors a resume to a job description using a configurable OpenAI-compatible endpoint (default Ollama at `http://localhost:11434/v1`).

Components:
- `resume_tailor/client.py` — minimal OpenAI-compatible chat client over the standard library (no external deps). Defaults to Ollama; base URL and model are configurable. No API keys required or stored.
- `resume_tailor/keyword.py` — pure-Python keyword extraction and matching between resume and job description; reports matched, missing, and resume-only keywords plus a match score in [0, 1]. Local-first, no network.
- `resume_tailor/tailor.py` — orchestrates keyword matching + LLM rewrite (with a local keyword-only fallback when the LLM is unavailable) and writes local JSON output.
- `resume_tailor/cli.py` — argparse CLI entry point installed as the `resume-tailor` command. Options: `--resume`, `--job-description`, `--output`, `--base-url`, `--model`, `--temperature`, `--max-tokens`, `--no-fallback`, `--no-llm`, `--quiet`.
- `tests/` — 17 tests using a mock OpenAI-compatible HTTP endpoint (no real LLM, no keys, no network). Covers client, keyword matching, tailor orchestration, JSON round-trip, and CLI happy/error paths.
- `pyproject.toml` — setuptools build, console script `resume-tailor`, Python >= 3.9.
- `LICENSE` — MIT, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`.
- `README.md` — usage guide crediting Asdale Dynamics, LLC (Dylan Asdale, Indiana).

## How to run

Install:

```bash
pip install .
```

(This also installs the `resume-tailor` command. Add `--break-system-packages` if your environment requires it.)

Run against Ollama (default):

```bash
ollama serve
resume-tailor --resume resume.txt --job-description job_description.txt --output tailored_resume.json
```

Run without an LLM (keyword-only local output):

```bash
resume-tailor --resume resume.txt --job-description job_description.txt --no-llm --output tailored_resume.json
```

Run tests:

```bash
pip install pytest
pytest
```

## Verification results

- `pip install .` — builds and installs successfully; `resume-tailor --help` works.
- `python -m pytest -q` — **17 passed** (mock endpoint; no keys).
- CLI smoke test with `--no-llm` — wrote `tailored_resume.json` with correct keys (`base_url`, `created_at`, `job_description`, `keywords`, `model`, `resume`, `tailored_resume`), correct keyword score, and a "Targeted Keywords" section.

## Known gaps

- Keyword extraction keeps capitalized sentence-initial words (e.g. "Need" from "Need Python..."), so a JD keyword list may include stray sentence-starter words. This is cosmetic; matching logic is case-insensitive and correct.
- The LLM rewrite only engages when an endpoint is reachable; otherwise the keyword-only fallback is used (unless `--no-fallback` is set, which then errors). No built-in retry/backoff for flaky endpoints.
- No retries, no streaming, no authentication headers — intentionally minimal and secret-free.
- Tests mock a single fixed assistant reply; they do not assert on temperature/max_tokens pass-through to the mock.
- No packaging for Windows/macOS beyond the pure-Python wheel/source install; tested on Linux Python 3.13.

## Credit

Built and maintained by Asdale Dynamics, LLC (Dylan Asdale, Indiana). MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
