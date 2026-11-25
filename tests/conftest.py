"""Shared pytest fixtures: mock OpenAI-compatible endpoints (no keys)."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

import pytest

from resume_tailor.client import OpenAICompatibleClient

FIXED_TAILORED_RESUME = (
    "Jane Doe\nSenior Software Engineer\n\n"
    "PROFESSIONAL SUMMARY\nPython developer with AWS and Kubernetes experience.\n\n"
    "EXPERIENCE\n... tailored content ...\n"
)


class _MockHandler(BaseHTTPRequestHandler):
    def __init__(
        self,
        *args,
        response_factory: Callable[[dict], tuple[int, dict]],
        **kwargs,
    ):
        self._response_factory = response_factory
        super().__init__(*args, **kwargs)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b""
        try:
            payload = json.loads(body) if body else {}
        except json.JSONDecodeError:
            payload = {}
        status, payload_out = self._response_factory(payload)
        data = json.dumps(payload_out).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):  # noqa: A002 - silence server logs
        return


def _default_response_factory(_payload: dict) -> tuple[int, dict]:
    return 200, {
        "choices": [
            {"message": {"role": "assistant", "content": FIXED_TAILORED_RESUME}}
        ]
    }


@pytest.fixture
def mock_endpoint():
    """Run a mock OpenAI-compatible chat/completions endpoint on a free port."""
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        lambda *a, **k: _MockHandler(*a, response_factory=_default_response_factory, **k),
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        yield f"http://127.0.0.1:{port}/v1"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def client(mock_endpoint):
    """OpenAICompatibleClient pointed at the mock endpoint."""
    return OpenAICompatibleClient(base_url=mock_endpoint, model="test-model")


@pytest.fixture
def sample_resume() -> str:
    return (
        "Jane Doe\nSoftware Engineer\n\n"
        "Summary: Python developer.\n\n"
        "Experience: Built APIs with Python and SQL.\n"
    )


@pytest.fixture
def sample_job_description() -> str:
    return (
        "We are hiring a Senior Python Engineer with AWS, Kubernetes, and "
        "Docker experience. You will design scalable services.\n"
    )
