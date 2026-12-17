# QA Sandbox

An open-source, self-hosted tool that rehearses a pull request before it reaches production.
It runs the **deployed (baseline)** build and the **merge candidate** build in separate,
disposable environments, exercises both with the same scenarios, and produces a QA report
showing what changed, what broke, the evidence collected, and how to reproduce each finding.

See [docs/project-plan.md](docs/project-plan.md) for the full plan and
[docs/architecture.md](docs/architecture.md) for how the code is laid out.

## Status

Early scaffold for milestone 1 ("prove the core workflow"): one Dockerized HTTP API backed by
PostgreSQL, a small approved suite, baseline vs. candidate comparison, and a Markdown report.
AI-assisted test selection (milestone 2) is stubbed out under `src/qa_sandbox/ai/`.

## Layout

```
src/qa_sandbox/        runner package
  cli.py               `qa-sandbox` command line entry point
  config.py            per-repo config (sandbox.yaml) loading
  scenario.py          scenario model + validation
  environments.py      disposable baseline/candidate environments (Docker Compose)
  runner.py            executes scenario steps and collects evidence
  compare.py           classifies results into report statuses
  report.py            renders the QA report
  ai/                  model providers (hosted + Ollama), not wired up yet
scenarios/             approved, versioned regression scenarios
fixtures/              versioned synthetic seed data (fresh and older records)
examples/orders-api/   demo app with a deliberate duplicate-invoice bug
tests/                 unit tests for the runner itself
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest

# Validate the approved scenarios against the example config
qa-sandbox validate --config examples/orders-api/sandbox.yaml

# Run the worked example (needs Docker): baseline vs. a candidate that double-invoices
# URLs and database URLs for both builds come from the `environments` block in sandbox.yaml.
docker compose -f examples/orders-api/docker-compose.yml down -v   # start from a clean database
docker compose -f examples/orders-api/docker-compose.yml up -d --build
qa-sandbox run --config examples/orders-api/sandbox.yaml   # expect 1 Regression
docker compose -f examples/orders-api/docker-compose.yml down -v
```

## Report statuses

| Status | Meaning |
| --- | --- |
| Passed | The scenario ran and met its declared expectations. |
| Regression | The candidate violated an approved expectation that the baseline met. |
| Existing issue | Both builds violated the same approved expectation. |
| Expected change | The observed difference matched the PR's approved intent. |
| Needs review | A meaningful difference was observed and its intent or cause is unclear. |
| Could not run | The plan, fixture, or environment prevented evaluation. |
| Skipped | A case or exploratory pass was omitted, with the reason recorded. |

## License

MIT, see [LICENSE](LICENSE).
