"""Pydantic data models used across the agent."""
from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


Priority = Literal["P0", "P1", "P2", "P3"]
TestType = Literal[
    "Functional",
    "Negative",
    "Boundary",
    "Integration",
    "End-to-End",
    "Performance",
    "Security",
    "Usability",
    "Accessibility",
    "Regression",
]


class TestStep(BaseModel):
    step: int = Field(..., description="1-based step number")
    action: str = Field(..., description="Action the tester should perform")
    expected: str = Field(..., description="Observable expected result")


class TestCase(BaseModel):
    id: str = Field(..., description="Stable test case identifier, e.g. TC-001")
    title: str
    requirement_ref: Optional[str] = Field(
        None, description="The use case / requirement this test traces back to"
    )
    type: TestType = "Functional"
    priority: Priority = "P2"
    preconditions: List[str] = Field(default_factory=list)
    test_data: List[str] = Field(default_factory=list)
    steps: List[TestStep] = Field(default_factory=list)
    expected_result: str = ""
    postconditions: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)


class TestStrategy(BaseModel):
    summary: str
    objectives: List[str] = Field(default_factory=list)
    in_scope: List[str] = Field(default_factory=list)
    out_of_scope: List[str] = Field(default_factory=list)
    test_levels: List[str] = Field(default_factory=list)
    test_types: List[str] = Field(default_factory=list)
    environments: List[str] = Field(default_factory=list)
    entry_criteria: List[str] = Field(default_factory=list)
    exit_criteria: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)


class GenerationResult(BaseModel):
    document_name: str
    document_chars: int
    provider: str = Field(..., description="'openai', 'anthropic', or 'fallback'")
    strategy: TestStrategy
    test_cases: List[TestCase]
