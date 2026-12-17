"""Execute a scenario against one environment and collect evidence."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import httpx

from .environments import Environment
from .scenario import Scenario


@dataclass
class StepResult:
    step: str
    attempt: int
    status_code: int | None
    body: str | None
    error: str | None = None


@dataclass
class Outcome:
    environment: str
    build_ref: str
    started: bool = True
    steps: list[StepResult] = field(default_factory=list)
    checks: dict[str, bool] = field(default_factory=dict)  # rule -> met?
    observed: dict[str, object] = field(default_factory=dict)  # rule -> observed value
    unmeasured: dict[str, str] = field(default_factory=dict)  # rule -> why it wasn't measured

    @property
    def violated(self) -> set[str]:
        return {rule for rule, ok in self.checks.items() if not ok}


def _sql_count(database_url: str, query: str) -> int:
    import psycopg

    with psycopg.connect(database_url) as conn, conn.cursor() as cur:
        cur.execute(query)
        return int(cur.fetchone()[0])


def run_scenario(scenario: Scenario, env: Environment, timeout: float = 10.0) -> Outcome:
    outcome = Outcome(environment=env.label, build_ref=env.build_ref)
    with httpx.Client(base_url=env.base_url, timeout=timeout) as client:
        for step in scenario.steps:
            # TODO: support step.concurrent via a thread pool for race scenarios.
            for attempt in range(1, step.repeat + 1):
                if step.delay_ms:
                    time.sleep(step.delay_ms / 1000)
                try:
                    r = client.request(step.method, step.path, json=step.json_body)
                    outcome.steps.append(StepResult(step.name, attempt, r.status_code, r.text))
                except httpx.HTTPError as exc:
                    outcome.steps.append(StepResult(step.name, attempt, None, None, str(exc)))

    for exp in scenario.expectations:
        if exp.kind == "status":
            codes = [s.status_code for s in outcome.steps if s.step == exp.step]
            outcome.observed[exp.rule] = codes
            outcome.checks[exp.rule] = bool(codes) and all(c == exp.equals for c in codes)
        elif exp.kind == "sql_count":
            if not env.database_url:
                outcome.unmeasured[exp.rule] = f"no database URL configured for {env.label}"
                continue
            try:
                value = _sql_count(env.database_url, exp.query or "")
            except Exception as exc:  # noqa: BLE001 - any DB failure means "not measured"
                reason = " ".join(str(exc).split())  # keep the report on one line
                outcome.unmeasured[exp.rule] = f"database query failed on {env.label}: {reason}"
                continue
            outcome.observed[exp.rule] = value
            outcome.checks[exp.rule] = value == exp.equals
    return outcome
