"""Model provider interface. Hosted calls go straight from the team's installation."""

from __future__ import annotations

from typing import Protocol

from ..scenario import Scenario


class ScenarioProposer(Protocol):
    def propose(self, context: dict[str, str], max_scenarios: int) -> list[Scenario]: ...


class DisabledProposer:
    """Used when no model is configured or the model is unavailable; the report records a skip."""

    def propose(self, context: dict[str, str], max_scenarios: int) -> list[Scenario]:
        return []


class AnthropicProposer:
    def __init__(self, model: str) -> None:
        self.model = model

    def propose(self, context: dict[str, str], max_scenarios: int) -> list[Scenario]:
        raise NotImplementedError("Milestone 2")


class OllamaProposer:
    def __init__(self, model: str, host: str = "http://localhost:11434") -> None:
        self.model, self.host = model, host

    def propose(self, context: dict[str, str], max_scenarios: int) -> list[Scenario]:
        raise NotImplementedError("Milestone 2")


def get_proposer(provider: str, model: str | None) -> ScenarioProposer:
    if provider == "anthropic" and model:
        return AnthropicProposer(model)
    if provider == "ollama" and model:
        return OllamaProposer(model)
    return DisabledProposer()
