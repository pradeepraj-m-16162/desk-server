"""Test-strategy / test-case generation agent.

The agent supports three back-ends, in order of preference:
  1. OpenAI (if ``OPENAI_API_KEY`` is set)
  2. Anthropic (if ``ANTHROPIC_API_KEY`` is set)
  3. A deterministic offline fallback that builds a sensible strategy and a
     set of structured test cases directly from the document text. This means
     the application is fully usable without any external API access.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Tuple

import httpx

from .models import GenerationResult, TestCase, TestStep, TestStrategy
from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

MAX_DOC_CHARS = 60_000


def generate(document_name: str, document_text: str) -> GenerationResult:
    """Generate a strategy and test cases for the given document text."""
    text = (document_text or "").strip()
    if not text:
        raise ValueError("Document is empty after extraction.")

    truncated = text[:MAX_DOC_CHARS]

    provider = "fallback"
    payload: Dict[str, Any] | None = None

    if os.getenv("OPENAI_API_KEY"):
        try:
            payload = _call_openai(truncated)
            provider = "openai"
        except Exception:
            payload = None

    if payload is None and os.getenv("ANTHROPIC_API_KEY"):
        try:
            payload = _call_anthropic(truncated)
            provider = "anthropic"
        except Exception:
            payload = None

    if payload is None:
        payload = _fallback_generate(truncated)
        provider = "fallback"

    strategy = TestStrategy(**payload["strategy"])
    cases_raw = payload.get("test_cases") or []
    cases: List[TestCase] = []
    for i, raw in enumerate(cases_raw, start=1):
        if "id" not in raw or not raw["id"]:
            raw["id"] = f"TC-{i:03d}"
        steps_raw = raw.get("steps") or []
        steps: List[TestStep] = []
        for j, s in enumerate(steps_raw, start=1):
            steps.append(
                TestStep(
                    step=int(s.get("step", j)),
                    action=str(s.get("action", "")).strip() or "(action)",
                    expected=str(s.get("expected", "")).strip() or "(expected)",
                )
            )
        raw["steps"] = steps
        cases.append(TestCase(**raw))

    return GenerationResult(
        document_name=document_name,
        document_chars=len(text),
        provider=provider,
        strategy=strategy,
        test_cases=cases,
    )


def _call_openai(document: str) -> Dict[str, Any]:
    api_key = os.environ["OPENAI_API_KEY"]
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(document=document)},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
    }
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
    content = data["choices"][0]["message"]["content"]
    return _coerce_json(content)


def _call_anthropic(document: str) -> Dict[str, Any]:
    api_key = os.environ["ANTHROPIC_API_KEY"]
    model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
    body = {
        "model": model,
        "max_tokens": 4000,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(document=document),
            }
        ],
        "temperature": 0.2,
    }
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
    content = "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    )
    return _coerce_json(content)


def _coerce_json(content: str) -> Dict[str, Any]:
    """Parse JSON from a model response, tolerating markdown fences."""
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?", "", content).strip()
        if content.endswith("```"):
            content = content[: -3].strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


# ---------------------------------------------------------------------------
# Deterministic offline fallback
# ---------------------------------------------------------------------------

_ACTOR_HINTS = (
    "user", "admin", "customer", "actor", "operator", "manager",
    "system", "guest", "visitor", "agent",
)
_NEG_HINTS = ("invalid", "error", "fail", "unauthorized", "denied", "missing", "empty")


def _split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip(" -•\t") for p in parts if p and p.strip()]


def _extract_features(text: str) -> List[Tuple[str, str]]:
    """Heuristically pull (title, description) feature/requirement pairs."""
    features: List[Tuple[str, str]] = []
    seen: set[str] = set()

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^(?:#+\s+|\d+[.)]\s+|[-*•]\s+)(.{4,160})$", line)
        if m:
            title = m.group(1).strip().rstrip(":")
            key = title.lower()
            if key not in seen:
                seen.add(key)
                features.append((title, line))

    if len(features) < 3:
        for sent in _split_sentences(text):
            low = sent.lower()
            if any(
                kw in low
                for kw in (
                    "shall", "should", "must", "the system", "users can",
                    "user can", "allows", "able to", "supports", "enables",
                )
            ):
                title = sent[:120]
                key = title.lower()
                if key not in seen:
                    seen.add(key)
                    features.append((title, sent))
                if len(features) >= 12:
                    break

    if not features:
        sentences = _split_sentences(text)[:8]
        features = [(s[:120], s) for s in sentences]

    return features[:15]


def _detect_actors(text: str) -> List[str]:
    low = text.lower()
    found = [a.capitalize() for a in _ACTOR_HINTS if a in low]
    return sorted(set(found)) or ["End User"]


def _fallback_generate(text: str) -> Dict[str, Any]:
    actors = _detect_actors(text)
    features = _extract_features(text)
    n_words = len(text.split())

    strategy = {
        "summary": (
            "Validate that the system implements the documented use cases "
            "correctly, securely, and with a good user experience. Coverage "
            f"focuses on {len(features)} primary flows derived from the "
            f"document (~{n_words} words)."
        ),
        "objectives": [
            "Verify each documented requirement is implemented and behaves as specified.",
            "Detect defects early through layered testing (unit, integration, system, UAT).",
            "Ensure the product meets quality gates before release.",
            "Provide traceability between requirements and executed test cases.",
        ],
        "in_scope": [f"Use case: {title}" for title, _ in features] or ["All documented flows"],
        "out_of_scope": [
            "Third-party services beyond their documented contracts",
            "Load testing beyond the documented performance targets",
        ],
        "test_levels": ["Unit", "Integration", "System", "User Acceptance"],
        "test_types": [
            "Functional", "Negative", "Boundary", "Integration",
            "End-to-End", "Regression", "Security", "Usability", "Accessibility",
        ],
        "environments": ["Local dev", "CI", "Staging", "Pre-production / UAT"],
        "entry_criteria": [
            "Requirements are reviewed and approved.",
            "Build is deployed to the target test environment and is reachable.",
            "Test data and accounts are provisioned.",
        ],
        "exit_criteria": [
            "100% of P0 and P1 test cases executed.",
            "No open Severity-1 or Severity-2 defects.",
            "Code coverage and regression results meet agreed thresholds.",
        ],
        "risks": [
            "Ambiguous or incomplete requirements may cause missed test coverage.",
            "Unstable test environments could delay execution.",
            "Tight integration with external systems may introduce flakiness.",
        ],
        "assumptions": [
            "The document under test reflects the intended product behavior.",
            f"Primary actors include: {', '.join(actors)}.",
            "Required test infrastructure and data will be made available.",
        ],
        "tools": ["pytest / JUnit", "Postman or REST client", "Playwright or Selenium", "JIRA / Xray"],
        "deliverables": [
            "Test strategy document",
            "Test case repository with traceability matrix",
            "Execution reports and defect logs",
            "Release readiness report",
        ],
    }

    test_cases: List[Dict[str, Any]] = []
    counter = 1

    def _add(case: Dict[str, Any]) -> None:
        nonlocal counter
        case["id"] = f"TC-{counter:03d}"
        counter += 1
        test_cases.append(case)

    for title, _desc in features:
        clean_title = title.strip().rstrip(".")
        ref = clean_title[:80]

        _add({
            "title": f"Happy path: {clean_title}",
            "requirement_ref": ref,
            "type": "Functional",
            "priority": "P1",
            "preconditions": [
                f"{actors[0]} is authenticated and authorized.",
                "System is in a known good state with required test data.",
            ],
            "test_data": ["Valid inputs that satisfy all documented constraints."],
            "steps": [
                {"step": 1, "action": f"Navigate to the feature: '{clean_title}'.",
                 "expected": "Feature is accessible and renders without errors."},
                {"step": 2, "action": "Provide valid inputs as documented.",
                 "expected": "Inputs are accepted and validated."},
                {"step": 3, "action": "Submit / trigger the action.",
                 "expected": "System executes the flow successfully."},
            ],
            "expected_result": f"The system fulfils '{clean_title}' end-to-end without errors.",
            "postconditions": ["System state reflects the successful operation."],
            "tags": ["happy-path", "smoke"],
        })

        _add({
            "title": f"Negative: {clean_title} with invalid input",
            "requirement_ref": ref,
            "type": "Negative",
            "priority": "P2",
            "preconditions": [f"{actors[0]} is authenticated."],
            "test_data": ["Inputs that violate one or more documented validation rules."],
            "steps": [
                {"step": 1, "action": f"Open '{clean_title}'.",
                 "expected": "Feature is visible."},
                {"step": 2, "action": "Submit invalid inputs (empty / wrong type / out of range).",
                 "expected": "A clear, user-friendly validation message is shown."},
                {"step": 3, "action": "Confirm no state change occurred.",
                 "expected": "System state is unchanged; no partial writes."},
            ],
            "expected_result": "Invalid input is rejected with a helpful error and no side-effects.",
            "postconditions": ["System state unchanged."],
            "tags": ["negative", "validation"],
        })

        _add({
            "title": f"Boundary: {clean_title} edge values",
            "requirement_ref": ref,
            "type": "Boundary",
            "priority": "P2",
            "preconditions": [f"{actors[0]} is authenticated."],
            "test_data": ["Min, max, just-below-min and just-above-max values for each documented field."],
            "steps": [
                {"step": 1, "action": "Submit values exactly at documented minimum.",
                 "expected": "Accepted."},
                {"step": 2, "action": "Submit values exactly at documented maximum.",
                 "expected": "Accepted."},
                {"step": 3, "action": "Submit values just outside the documented range.",
                 "expected": "Rejected with a clear validation error."},
            ],
            "expected_result": "All boundary values behave per specification.",
            "postconditions": [],
            "tags": ["boundary"],
        })

    _add({
        "title": "Authorization: unauthenticated access is blocked",
        "requirement_ref": "Cross-cutting / Security",
        "type": "Security",
        "priority": "P1",
        "preconditions": ["No active session."],
        "test_data": ["Direct URLs / API endpoints to protected resources."],
        "steps": [
            {"step": 1, "action": "Attempt to access a protected resource without logging in.",
             "expected": "Request is denied (HTTP 401/403) or redirected to login."},
            {"step": 2, "action": "Inspect response body and headers.",
             "expected": "No sensitive data is leaked."},
        ],
        "expected_result": "Unauthenticated callers cannot access protected functionality.",
        "postconditions": [],
        "tags": ["security", "auth"],
    })

    _add({
        "title": "Role-based access control",
        "requirement_ref": "Cross-cutting / Security",
        "type": "Security",
        "priority": "P1",
        "preconditions": ["At least two roles with different permissions exist."],
        "test_data": ["A low-privilege account and a high-privilege account."],
        "steps": [
            {"step": 1, "action": "Sign in as a low-privilege user and attempt a privileged action.",
             "expected": "Action is denied with an appropriate message."},
            {"step": 2, "action": "Sign in as a high-privilege user and perform the same action.",
             "expected": "Action succeeds."},
        ],
        "expected_result": "Only authorized roles can perform privileged actions.",
        "postconditions": [],
        "tags": ["security", "rbac"],
    })

    _add({
        "title": "Performance: typical operation responds within target",
        "requirement_ref": "Non-functional / Performance",
        "type": "Performance",
        "priority": "P2",
        "preconditions": ["Staging environment with representative data volume."],
        "test_data": ["Realistic payload sizes."],
        "steps": [
            {"step": 1, "action": "Execute the most common user flow 50 times sequentially.",
             "expected": "p95 response time is within the documented target (or <2s if unspecified)."},
            {"step": 2, "action": "Execute 10 concurrent users for 1 minute.",
             "expected": "Error rate is 0% and p95 stays within target."},
        ],
        "expected_result": "System meets agreed performance SLOs under typical load.",
        "postconditions": [],
        "tags": ["performance", "non-functional"],
    })

    _add({
        "title": "Accessibility: keyboard navigation and screen-reader basics",
        "requirement_ref": "Non-functional / Accessibility",
        "type": "Accessibility",
        "priority": "P3",
        "preconditions": ["UI is reachable in a supported browser."],
        "test_data": [],
        "steps": [
            {"step": 1, "action": "Tab through all interactive elements on the primary screen.",
             "expected": "Focus order is logical and visible."},
            {"step": 2, "action": "Run an automated a11y scan (axe-core).",
             "expected": "No critical or serious violations."},
        ],
        "expected_result": "Primary flows meet WCAG 2.1 AA basics.",
        "postconditions": [],
        "tags": ["a11y", "non-functional"],
    })

    _add({
        "title": "Regression: previously released flows still pass",
        "requirement_ref": "Cross-cutting / Regression",
        "type": "Regression",
        "priority": "P1",
        "preconditions": ["Latest build deployed to staging."],
        "test_data": [],
        "steps": [
            {"step": 1, "action": "Run the smoke regression suite.",
             "expected": "All previously passing tests still pass."},
        ],
        "expected_result": "No regressions introduced by recent changes.",
        "postconditions": [],
        "tags": ["regression"],
    })

    return {"strategy": strategy, "test_cases": test_cases}
