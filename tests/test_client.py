"""Tests for the LLM client (mock endpoint; no keys)."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from resume_tailor.client import LLMClientError, OpenAICompatibleClient


def test_client_returns_assistant_message(mock_endpoint, client):
    reply = client.chat(
        [{"role": "user", "content": "tailor this resume"}],
        temperature=0.2,
        max_tokens=256,
    )
    assert "Senior Software Engineer" in reply
    assert "Python developer" in reply


def test_client_defaults():
    client = OpenAICompatibleClient()
    assert client.base_url == "http://localhost:11434/v1"
    assert client.model == "llama3.2"


def _start_endpoint(factory):
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        lambda *a, **k: _MockHandler(*a, response_factory=factory, **k),
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


class _MockHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, response_factory, **kwargs):
        self._response_factory = response_factory
        super().__init__(*args, **kwargs)

    def do_POST(self):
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

    def log_message(self, format, *args):  # noqa: A002
        return


def test_client_http_error_raises(mock_endpoint):
    server = _start_endpoint(lambda _payload: (502, {"error": "bad gateway"}))
    port = server.server_address[1]
    try:
        client = OpenAICompatibleClient(base_url=f"http://127.0.0.1:{port}/v1")
        with pytest.raises(LLMClientError):
            client.chat([{"role": "user", "content": "x"}])
    finally:
        server.shutdown()
        server.server_close()


def test_client_invalid_json_raises(mock_endpoint):
    server = _start_endpoint(lambda _payload: (200, "not json"))
    port = server.server_address[1]
    try:
        client = OpenAICompatibleClient(base_url=f"http://127.0.0.1:{port}/v1")
        with pytest.raises(LLMClientError):
            client.chat([{"role": "user", "content": "x"}])
    finally:
        server.shutdown()
        server.server_close()


def test_client_unreachable():
    client = OpenAICompatibleClient(base_url="http://127.0.0.1:1/v1", timeout=2)
    with pytest.raises(LLMClientError):
        client.chat([{"role": "user", "content": "x"}])
