"""Scenario model and pre-execution validation."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, ValidationError


class Step(BaseModel):
    name: str
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str
    json_body: dict | None = Field(default=None, alias="json")
    repeat: int = 1
    delay_ms: int = 0
    concurrent: bool = False


class Expectation(BaseModel):
    rule: str = Field(description="Business rule or acceptance criterion this check comes from")
    kind: Literal["status", "sql_count"]
    step: str | None = None  # for kind=status
    equals: int
    query: str | None = None  # for kind=sql_count


class Scenario(BaseModel):
    id: str
    version: int = 1
    title: str
    reason: str
    source: Literal["approved", "ai"] = "approved"
    fixture: str
    steps: list[Step]
    expectations: list[Expectation]


class ScenarioProblem(BaseModel):
    scenario_id: str
    problem: str


def load_scenarios(directory: Path) -> tuple[list[Scenario], list[ScenarioProblem]]:
    scenarios: list[Scenario] = []
    problems: list[ScenarioProblem] = []
    for f in sorted(directory.glob("*.yaml")):
        try:
            scenarios.append(Scenario.model_validate(yaml.safe_load(f.read_text())))
        except (ValidationError, yaml.YAMLError) as exc:
            problems.append(ScenarioProblem(scenario_id=f.stem, problem=f"malformed: {exc}"))
    return scenarios, problems


def validate(scenario: Scenario, fixtures_dir: Path) -> list[str]:
    """Return reasons the scenario cannot run. Empty list means runnable."""
    issues: list[str] = []
    if not (fixtures_dir / scenario.fixture).exists():
        issues.append(f"missing fixture: {scenario.fixture}")
    step_names = {s.name for s in scenario.steps}
    for exp in scenario.expectations:
        if exp.kind == "status" and exp.step not in step_names:
            issues.append(f"expectation for rule '{exp.rule}' refers to unknown step '{exp.step}'")
        if exp.kind == "sql_count" and not exp.query:
            issues.append(f"sql_count expectation for rule '{exp.rule}' has no query")
    # TODO: check request shape against the API spec (OpenAPI) when configured.
    return issues
