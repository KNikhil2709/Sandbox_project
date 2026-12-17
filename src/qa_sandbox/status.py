from enum import StrEnum


class Status(StrEnum):
    PASSED = "Passed"
    REGRESSION = "Regression"
    EXISTING_ISSUE = "Existing issue"
    EXPECTED_CHANGE = "Expected change"
    NEEDS_REVIEW = "Needs review"
    COULD_NOT_RUN = "Could not run"
    SKIPPED = "Skipped"


# Order used when presenting results: confirmed problems first.
REPORT_ORDER = [
    Status.REGRESSION,
    Status.NEEDS_REVIEW,
    Status.EXISTING_ISSUE,
    Status.COULD_NOT_RUN,
    Status.EXPECTED_CHANGE,
    Status.SKIPPED,
    Status.PASSED,
]
