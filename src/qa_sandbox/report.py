"""Render the QA report. Leads with confirmed findings; raw evidence goes below."""

from __future__ import annotations

from dataclasses import dataclass

from .runner import Outcome
from .scenario import Scenario
from .status import REPORT_ORDER, Status


@dataclass
class ScenarioResult:
    scenario: Scenario
    status: Status
    baseline: Outcome | None = None
    candidate: Outcome | None = None
    note: str = ""


def _observed(outcome: Outcome | None, rule: str) -> str:
    if outcome is None:
        return "not run"
    if rule in outcome.unmeasured:
        return f"not measured: {outcome.unmeasured[rule]}"
    return str(outcome.observed.get(rule, "not measured"))


def render_markdown(results: list[ScenarioResult], baseline_ref: str, candidate_ref: str) -> str:
    counts = {s: sum(r.status == s for r in results) for s in Status}
    lines = [
        "# QA Sandbox report",
        "",
        f"- Baseline (deployed): `{baseline_ref}`",
        f"- Candidate (merge): `{candidate_ref}`",
        "",
        "| Status | Count |",
        "| --- | --- |",
        *[f"| {s.value} | {counts[s]} |" for s in REPORT_ORDER if counts[s]],
        "",
    ]
    for status in REPORT_ORDER:
        group = [r for r in results if r.status == status]
        if not group:
            continue
        lines += [f"## {status.value}", ""]
        for r in group:
            sc = r.scenario
            lines.append(f"### {sc.title} (`{sc.id}` v{sc.version})")
            lines.append(f"_Why this scenario:_ {sc.reason}")
            if r.note:
                lines.append(f"_Note:_ {r.note}")
            for exp in sc.expectations:
                b = _observed(r.baseline, exp.rule)
                c = _observed(r.candidate, exp.rule)
                lines.append(
                    f"- Rule **{exp.rule}**: expected `{exp.equals}`, "
                    f"baseline `{b}`, candidate `{c}`"
                )
            lines.append(f"- Replay: `qa-sandbox replay {sc.id} --version {sc.version}`")
            lines.append("")
    return "\n".join(lines)
