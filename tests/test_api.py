"""End-to-end API tests using FastAPI's TestClient."""
from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(autouse=True)
def _no_external_keys(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


@pytest.fixture
def client():
    return TestClient(app)


SAMPLE = (
    b"# Use Case: Login\n"
    b"The system shall allow users to log in with email and password.\n"
    b"- Passwords must be at least 8 characters.\n"
    b"- After 5 failed attempts the account must be locked.\n"
)


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["provider"] == "fallback"
    assert ".pdf" in body["supported_extensions"]


def test_generate_with_file(client):
    files = {"file": ("login.md", io.BytesIO(SAMPLE), "text/markdown")}
    r = client.post("/api/generate", files=files)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["provider"] == "fallback"
    assert data["document_name"] == "login.md"
    assert len(data["test_cases"]) > 0
    assert data["strategy"]["summary"]


def test_generate_with_pasted_text(client):
    r = client.post("/api/generate", data={"text": SAMPLE.decode()})
    assert r.status_code == 200
    data = r.json()
    assert data["document_name"] == "pasted-text"
    assert len(data["test_cases"]) > 0


def test_generate_requires_input(client):
    r = client.post("/api/generate")
    assert r.status_code == 400


def test_export_endpoints(client):
    files = {"file": ("login.md", io.BytesIO(SAMPLE), "text/markdown")}
    gen = client.post("/api/generate", files=files).json()

    md = client.post("/api/export/markdown", json=gen)
    assert md.status_code == 200
    assert "Test Strategy" in md.text

    csv = client.post("/api/export/csv", json=gen)
    assert csv.status_code == 200
    assert csv.text.splitlines()[0].startswith("ID,Title,Type,Priority")
