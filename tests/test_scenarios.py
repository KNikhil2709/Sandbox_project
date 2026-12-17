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
