"""Prompt templates for the test-strategy agent."""

SYSTEM_PROMPT = """You are an expert Senior QA Architect.

You receive a use case / requirements document and produce two artifacts:
1. A concise but complete TEST STRATEGY.
2. A thorough set of TEST CASES that trace back to the requirements.

You MUST return a single valid JSON object that conforms exactly to the schema
provided by the user. Do not include any prose, markdown fences, or commentary
outside of the JSON. Use stable identifiers like TC-001, TC-002, ... for tests.

Quality bar:
- Strategy covers scope, levels (unit/integration/system/UAT), types
  (functional, negative, boundary, integration, e2e, performance, security,
  usability, accessibility, regression), environments, entry/exit criteria,
  risks, assumptions, tools, and deliverables.
- Test cases are atomic, deterministic and independently runnable. Each has
  preconditions, ordered steps with expected results, an overall expected
  result, priority (P0..P3), type, and a requirement_ref tracing back to a
  section / actor / flow in the source document.
- Include happy paths, alternate flows, negative cases, boundary values,
  permission/role checks, and at least a few non-functional checks where
  relevant (performance, security, accessibility).
"""

USER_PROMPT_TEMPLATE = """Use case / requirements document:
<<<DOCUMENT>>>
{document}
<<<END DOCUMENT>>>

Return JSON with exactly this shape (no extra keys, no comments):

{{
  "strategy": {{
    "summary": "string",
    "objectives": ["string"],
    "in_scope": ["string"],
    "out_of_scope": ["string"],
    "test_levels": ["string"],
    "test_types": ["string"],
    "environments": ["string"],
    "entry_criteria": ["string"],
    "exit_criteria": ["string"],
    "risks": ["string"],
    "assumptions": ["string"],
    "tools": ["string"],
    "deliverables": ["string"]
  }},
  "test_cases": [
    {{
      "id": "TC-001",
      "title": "string",
      "requirement_ref": "string",
      "type": "Functional|Negative|Boundary|Integration|End-to-End|Performance|Security|Usability|Accessibility|Regression",
      "priority": "P0|P1|P2|P3",
      "preconditions": ["string"],
      "test_data": ["string"],
      "steps": [
        {{"step": 1, "action": "string", "expected": "string"}}
      ],
      "expected_result": "string",
      "postconditions": ["string"],
      "tags": ["string"]
    }}
  ]
}}

Generate between 8 and 25 test cases depending on document complexity.
"""
