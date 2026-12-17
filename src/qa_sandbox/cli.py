from __future__ import annotations

from pathlib import Path

import typer

from .compare import classify
from .config import load_config
from .environments import Environment
from .report import ScenarioResult, render_markdown
from .runner import run_scenario
from .scenario import load_scenarios, validate
from .status import Status

app = typer.Typer(help="Rehearse a pull request against the deployed build.")


@app.command("validate")
def validate_cmd(config: Path = typer.Option(..., help="Path to sandbox.yaml")) -> None:
    """Check that approved scenarios are well formed and their fixtures exist."""
    cfg = load_config(config)
    scenarios, problems = load_scenarios(cfg.resolve(cfg.scenarios_dir))
    bad = len(problems)
    for p in problems:
        typer.echo(f"[could not run] {p.scenario_id}: {p.problem}")
    for sc in scenarios:
        issues = validate(sc, cfg.resolve(cfg.fixtures_dir))
        for i in issues:
            typer.echo(f"[could not run] {sc.id}: {i}")
        bad += bool(issues)
    typer.echo(f"{len(scenarios)} scenario(s) loaded, {bad} with problems")
    raise typer.Exit(code=1 if bad else 0)


@app.command("run")
def run_cmd(
    config: Path = typer.Option(..., help="Path to sandbox.yaml"),
    baseline_url: str = typer.Option(...),
    candidate_url: str = typer.Option(...),
    baseline_ref: str = typer.Option("deployed"),
    candidate_ref: str = typer.Option("merge-candidate"),
    baseline_db: str | None = typer.Option(None, envvar="QA_BASELINE_DATABASE_URL"),
    candidate_db: str | None = typer.Option(None, envvar="QA_CANDIDATE_DATABASE_URL"),
    out: Path = typer.Option(Path("reports/report.md")),
) -> None:
    """Run approved scenarios on both builds and write a Markdown report."""
    cfg = load_config(config)
    base = Environment("baseline", baseline_ref, baseline_url, baseline_db)
    cand = Environment("candidate", candidate_ref, candidate_url, candidate_db)
    scenarios, _ = load_scenarios(cfg.resolve(cfg.scenarios_dir))

    results: list[ScenarioResult] = []
    for sc in scenarios:
        issues = validate(sc, cfg.resolve(cfg.fixtures_dir))
        if issues:
            results.append(ScenarioResult(sc, Status.COULD_NOT_RUN, note="; ".join(issues)))
            continue
        # TODO: reset and seed each environment from sc.fixture before running.
        b = run_scenario(sc, base)
        c = run_scenario(sc, cand)
        results.append(ScenarioResult(sc, classify(b, c), b, c))

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_markdown(results, baseline_ref, candidate_ref))
    typer.echo(f"Report written to {out}")


if __name__ == "__main__":
    app()
