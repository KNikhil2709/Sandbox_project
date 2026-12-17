from pathlib import Path

from qa_sandbox.config import load_config
from qa_sandbox.scenario import Scenario, load_scenarios, validate

ROOT = Path(__file__).resolve().parents[1]


def test_example_config_and_scenarios_are_valid():
    cfg = load_config(ROOT / "examples/orders-api/sandbox.yaml")
    scenarios, problems = load_scenarios(cfg.resolve(cfg.scenarios_dir))
    assert scenarios and not problems
    for sc in scenarios:
        assert validate(sc, cfg.resolve(cfg.fixtures_dir)) == []


def test_missing_fixture_is_reported():
    sc = Scenario(
        id="x", title="x", reason="x", fixture="nope.sql",
        steps=[{"name": "s", "method": "GET", "path": "/"}],
        expectations=[{"rule": "r", "kind": "status", "step": "s", "equals": 200}],
    )
    assert any("missing fixture" in i for i in validate(sc, ROOT / "fixtures"))


def test_example_config_has_database_urls_for_both_builds():
    cfg = load_config(ROOT / "examples/orders-api/sandbox.yaml")
    for label in ("baseline", "candidate"):
        assert cfg.environments[label].database_url


def test_sql_check_without_database_url_is_unmeasured():
    from qa_sandbox.environments import Environment
    from qa_sandbox.runner import run_scenario

    sc = Scenario(
        id="x", title="x", reason="x", fixture="f.sql", steps=[],
        expectations=[{"rule": "r", "kind": "sql_count", "query": "SELECT 1", "equals": 1}],
    )
    out = run_scenario(sc, Environment("baseline", "ref", "http://127.0.0.1:9"))
    assert "r" in out.unmeasured and "r" not in out.checks
