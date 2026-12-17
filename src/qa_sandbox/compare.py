"""Turn baseline and candidate outcomes into a report status."""

from __future__ import annotations

from .runner import Outcome
from .status import Status


def classify(
    baseline: Outcome | None,
    candidate: Outcome | None,
    expected_change_rules: set[str] | frozenset[str] = frozenset(),
) -> Status:
    """Classify one scenario.

    expected_change_rules: rules the PR's approved intent says will change behavior.
    """
    if baseline is None or candidate is None:
        return Status.COULD_NOT_RUN
    if not candidate.started:
        # A candidate that fails to start in a working environment is itself a finding.
        return Status.REGRESSION if baseline.started else Status.COULD_NOT_RUN
    if not baseline.started:
        return Status.COULD_NOT_RUN

    # Only compare rules that were actually measured on both builds.
    measured = baseline.checks.keys() & candidate.checks.keys()
    b, c = baseline.violated & measured, candidate.violated & measured
    candidate_only = c - b
    if candidate_only - set(expected_change_rules):
        # A measured regression stands even if some other rule could not be measured.
        return Status.REGRESSION
    if baseline.unmeasured or candidate.unmeasured:
        # Never report Passed for a check that produced no evidence.
        return Status.COULD_NOT_RUN
    if candidate_only:
        if candidate_only <= set(expected_change_rules):
            return Status.EXPECTED_CHANGE
        return Status.REGRESSION
    if c & b:
        return Status.EXISTING_ISSUE
    if b - c:
        # Candidate fixed something the baseline violated; intent is unclear without a PR rule.
        if (b - c) <= set(expected_change_rules):
            return Status.EXPECTED_CHANGE
        return Status.NEEDS_REVIEW
    return Status.PASSED
