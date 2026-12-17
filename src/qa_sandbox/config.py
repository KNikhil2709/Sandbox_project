"""Per-repository configuration, written once when a repo is connected."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class BuildRefs(BaseModel):
    baseline: str = Field(description="Release/build reference of the currently deployed build")
    candidate: str = Field(description="Build reference CI produces from the proposed merge")


class AppConfig(BaseModel):
    compose_file: str
    health_path: str = "/health"
    database_url_env: str = "DATABASE_URL"


class Limits(BaseModel):
    max_exploratory_scenarios: int = 5
    max_runtime_seconds: int = 600
    timing_repeats: int = 3


class ModelConfig(BaseModel):
    provider: str = "none"  # none | anthropic | ollama
    model: str | None = None
    allowed_context: list[str] = Field(
        default_factory=lambda: ["diff", "pr_description", "api_spec", "tests", "rules"]
    )


class EnvironmentDefaults(BaseModel):
    url: str | None = None
    database_url: str | None = None


class SandboxConfig(BaseModel):
    name: str
    app: AppConfig
    scenarios_dir: str = "scenarios"
    fixtures_dir: str = "fixtures"
    api_spec: str | None = None
    business_rules: str | None = None
    limits: Limits = Field(default_factory=Limits)
    model: ModelConfig = Field(default_factory=ModelConfig)
    # Optional defaults for local runs, keyed by "baseline" / "candidate". CLI flags win.
    environments: dict[str, EnvironmentDefaults] = Field(default_factory=dict)

    # Paths in the file are relative to the config file's directory.
    root: Path = Path(".")

    def resolve(self, rel: str) -> Path:
        return (self.root / rel).resolve()


def load_config(path: str | Path) -> SandboxConfig:
    path = Path(path)
    data = yaml.safe_load(path.read_text())
    cfg = SandboxConfig.model_validate(data)
    cfg.root = path.parent
    return cfg
