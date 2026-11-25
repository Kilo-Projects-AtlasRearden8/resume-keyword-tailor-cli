# resume-keyword-tailor-cli

A local-first Python CLI that tailors a resume to a job description, built by
**Asdale Dynamics, LLC** (Dylan Asdale, Indiana). Plain English, step by step,
never condescending — written for beginners and working professionals alike.

It compares your resume against a job description, highlights which keywords
you're missing, and rewrites your resume using any OpenAI-compatible endpoint
(default: Ollama running locally on `http://localhost:11434/v1`). Results are
saved as JSON on your machine. No API keys, no accounts, nothing leaves your
computer unless you choose to point it at a remote endpoint.

## Who this is for

Dylan Asdale is a registered nurse turned AI author and founder of Asdale
Dynamics, LLC (formed October 2026 in Indiana). Through his book *The Massive
AI Manual* and hub site dylanasdale.github.io, he explains AI "like a friend
would." This tool is part of the LLC's line of practical, local-first,
beginner-friendly open-source software: prompt tools, local-LLM utilities, and
small-business helpers anyone can run, read, and modify.

## Features

* **Keyword matching** — extracts keywords from the job description and shows
  which ones already appear in your resume and which are missing, plus a match
  score.
* **LLM tailoring** — rewrites your resume to target the job through any
  OpenAI-compatible chat endpoint (Ollama by default).
* **Local-first** — output is written to a JSON file on your disk. Works
  completely offline with Ollama, and includes a keyword-only mode when no LLM
  is available.
* **No secrets** — no API keys are required, and none are ever stored or
  logged.
* **Zero external dependencies** — pure Python standard library.

## Install

```bash
# From this folder
pip install .

# Or run straight from source
python -m resume_tailor.cli --help
```

This also installs the `resume-tailor` command.

## Usage

### 1. Start Ollama (default endpoint)

```bash
ollama serve
ollama pull llama3.2   # or any model you have
```

### 2. Prepare your inputs

Save your resume and the job description as plain text files:

```text
resume.txt
job_description.txt
```

### 3. Run the CLI

```bash
resume-tailor \
  --resume resume.txt \
  --job-description job_description.txt \
  --output tailored_resume.json
```

### Options

| Option | Default | Meaning |
|---|---|---|
| `--resume` | (required) | Path to your resume text file. |
| `--job-description` | (required) | Path to the job description text file. |
| `--output` | `tailored_resume.json` | Where to write the local JSON result. |
| `--base-url` | `http://localhost:11434/v1` | OpenAI-compatible endpoint (Ollama by default). |
| `--model` | `llama3.2` | Model name sent to the endpoint. |
| `--temperature` | `0.3` | Sampling temperature. |
| `--max-tokens` | (endpoint default) | Cap on response length. |
| `--no-fallback` | off | Fail if the LLM is unreachable instead of using local keyword-only output. |
| `--no-llm` | off | Skip the LLM entirely; keyword-only local output. |
| `--quiet` | off | Suppress informational console output. |

### Example output (`tailored_resume.json`)

```json
{
  "resume": "...",
  "job_description": "...",
  "keywords": {
    "matched": ["Python", "SQL"],
    "missing": ["AWS", "Kubernetes", "Docker"],
    "resume_only": [],
    "score": 0.4
  },
  "tailored_resume": "...rewritten resume...",
  "model": "llama3.2",
  "base_url": "http://localhost:11434/v1",
  "created_at": "2026-11-25T16:20:00+00:00"
}
```

### Keyword-only mode (no LLM)

If you don't have Ollama running, `--no-llm` still produces a useful local
result: your resume plus a "Targeted Keywords" section listing the missing
job-description keywords so you can address them yourself.

```bash
resume-tailor --resume resume.txt --job-description job_description.txt --no-llm
```

## Tests

Tests use a mock HTTP endpoint — no real LLM, no keys, no network:

```bash
pip install pytest
pytest
```

## Credit

Built and maintained by **Asdale Dynamics, LLC** (Dylan Asdale, Indiana) —
beginner-friendly AI education, books, guides, and practical tools. Learn more
at dylanasdale.github.io.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
