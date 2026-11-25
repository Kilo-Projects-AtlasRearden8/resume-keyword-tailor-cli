"""Tests for the CLI entry point (mock endpoint; no keys)."""

from __future__ import annotations

from resume_tailor.cli import main


def test_cli_happy_path(tmp_path, mock_endpoint):
    resume_file = tmp_path / "resume.txt"
    resume_file.write_text("Jane Doe\nPython developer.\n", encoding="utf-8")
    jd_file = tmp_path / "jd.txt"
    jd_file.write_text("Need Python, AWS, Docker.\n", encoding="utf-8")
    out_file = tmp_path / "out.json"

    code = main(
        [
            "--resume",
            str(resume_file),
            "--job-description",
            str(jd_file),
            "--output",
            str(out_file),
            "--base-url",
            mock_endpoint,
            "--model",
            "test-model",
            "--quiet",
        ]
    )
    assert code == 0
    data = __import__("json").loads(out_file.read_text(encoding="utf-8"))
    assert "Senior Software Engineer" in data["tailored_resume"]
    assert data["model"] == "test-model"
    assert data["base_url"] == mock_endpoint


def test_cli_no_llm(tmp_path):
    resume_file = tmp_path / "resume.txt"
    resume_file.write_text("Jane Doe\nPython developer.\n", encoding="utf-8")
    jd_file = tmp_path / "jd.txt"
    jd_file.write_text("Need Python, AWS.\n", encoding="utf-8")
    out_file = tmp_path / "out.json"

    code = main(
        [
            "--resume",
            str(resume_file),
            "--job-description",
            str(jd_file),
            "--output",
            str(out_file),
            "--no-llm",
            "--quiet",
        ]
    )
    assert code == 0
    data = __import__("json").loads(out_file.read_text(encoding="utf-8"))
    assert "Targeted Keywords" in data["tailored_resume"]


def test_cli_missing_file(tmp_path):
    code = main(
        ["--resume", str(tmp_path / "nope.txt"), "--job-description", "/tmp/x", "--quiet"]
    )
    assert code == 1
