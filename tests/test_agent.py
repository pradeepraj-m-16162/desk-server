"""Tests for the offline fallback agent and exporters."""
from __future__ import annotations

import os
import re

import pytest

from app.agent import generate
from app.exporters import to_csv, to_markdown
from app.parsers import UnsupportedDocumentError, extract_text


SAMPLE_DOC = """
# Online Library Use Case

## UC-1: User Registration
The system shall allow a guest to register with email and password.
- Password must be at least 8 characters.
- Email must be unique.

## UC-2: Borrow Book
A registered user can borrow up to 5 books at a time.
The system must reject borrow requests exceeding this limit.

## UC-3: Admin Manage Catalog
An admin user can add, update, or remove books in the catalog.
"""


@pytest.fixture(autouse=True)
def _no_external_keys(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


def test_generate_fallback_produces_strategy_and_cases():
    result = generate("library.md", SAMPLE_DOC)
    assert result.provider == "fallback"
    assert result.document_name == "library.md"
    assert result.strategy.summary
    assert result.strategy.test_levels
    assert result.strategy.exit_criteria
    assert len(result.test_cases) >= 8

    ids = [tc.id for tc in result.test_cases]
    assert all(re.match(r"TC-\d{3}", i) for i in ids)
    assert len(set(ids)) == len(ids)

    types = {tc.type for tc in result.test_cases}
    assert {"Functional", "Negative", "Boundary"}.issubset(types)
    assert any(tc.type == "Security" for tc in result.test_cases)
    assert any(tc.type == "Performance" for tc in result.test_cases)

    for tc in result.test_cases:
        assert tc.title
        assert tc.steps, f"{tc.id} should have steps"
        assert all(s.action and s.expected for s in tc.steps)
        assert tc.priority in {"P0", "P1", "P2", "P3"}


def test_generate_rejects_empty_document():
    with pytest.raises(ValueError):
        generate("empty.txt", "   \n  ")


def test_export_markdown_and_csv_roundtrip():
    result = generate("library.md", SAMPLE_DOC)

    md = to_markdown(result)
    assert "# Test Strategy & Test Cases" in md
    assert "## 1. Test Strategy" in md
    assert "## 2. Test Cases" in md
    for tc in result.test_cases:
        assert tc.id in md

    csv_text = to_csv(result.test_cases)
    lines = csv_text.strip().splitlines()
    assert lines[0].startswith("ID,Title,Type,Priority")
    assert len(lines) >= len(result.test_cases) + 1


def test_extract_text_txt_and_md():
    text, kind = extract_text("notes.txt", b"hello world")
    assert kind == "txt"
    assert text == "hello world"

    text, kind = extract_text("doc.md", b"# Heading\n\nbody")
    assert kind == "md"
    assert "Heading" in text


def test_extract_text_unsupported():
    with pytest.raises(UnsupportedDocumentError):
        extract_text("image.png", b"\x89PNG")
