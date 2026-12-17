from qa_sandbox.compare import classify
from qa_sandbox.runner import Outcome
from qa_sandbox.status import Status


def outcome(label, **checks):
    o = Outcome(environment=label, build_ref=label)
    o.checks = dict(checks)
    return o


def test_passed():
    assert classify(outcome("b", r=True), outcome("c", r=True)) is Status.PASSED


def test_regression_candidate_only():
    assert classify(outcome("b", r=True), outcome("c", r=False)) is Status.REGRESSION


def test_existing_issue_both_violate():
    assert classify(outcome("b", r=False), outcome("c", r=False)) is Status.EXISTING_ISSUE


def test_expected_change_when_rule_is_in_pr_intent():
    result = classify(outcome("b", r=True), outcome("c", r=False), expected_change_rules={"r"})
    assert result is Status.EXPECTED_CHANGE


def test_needs_review_when_candidate_differs_without_intent():
    assert classify(outcome("b", r=False), outcome("c", r=True)) is Status.NEEDS_REVIEW


def test_candidate_failing_to_start_is_a_finding():
    c = outcome("c")
    c.started = False
    assert classify(outcome("b"), c) is Status.REGRESSION


def test_missing_outcome_could_not_run():
    assert classify(None, outcome("c")) is Status.COULD_NOT_RUN


def test_unmeasured_rule_is_could_not_run_not_passed():
    b, c = outcome("b", r=True), outcome("c", r=True)
    b.unmeasured = {"db": "no database URL"}
    c.unmeasured = {"db": "no database URL"}
    assert classify(b, c) is Status.COULD_NOT_RUN


def test_measured_regression_still_reported_when_another_rule_unmeasured():
    b, c = outcome("b", r=True), outcome("c", r=False)
    c.unmeasured = {"db": "query failed"}
    assert classify(b, c) is Status.REGRESSION


def test_rule_measured_on_one_side_only_is_not_compared():
    b, c = outcome("b"), outcome("c", r=False)
    b.unmeasured = {"r": "no database URL"}
    assert classify(b, c) is Status.COULD_NOT_RUN
