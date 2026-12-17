"""Disposable baseline/candidate environments.

Milestone 1 assumes the team's compose file can start one build per project name, each with its
own Postgres. This module is a thin wrapper; real isolation/cleanup hardening comes later.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass


@dataclass
class Environment:
    label: str  # "baseline" or "candidate"
    build_ref: str
    base_url: str
    database_url: str | None = None
    compose_file: str | None = None

    @property
    def project(self) -> str:
        return f"qa-sandbox-{self.label}"

    def up(self) -> None:
        if self.compose_file:
            subprocess.run(
                ["docker", "compose", "-p", self.project, "-f", self.compose_file, "up", "-d"],
                check=True,
            )

    def down(self) -> None:
        if self.compose_file:
            subprocess.run(
                ["docker", "compose", "-p", self.project, "-f", self.compose_file, "down", "-v"],
                check=False,
            )
