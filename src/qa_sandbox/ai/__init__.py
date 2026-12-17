"""AI-assisted scenario proposal (milestone 2).

The model gets read-only context (PR description, diff, API spec, nearby tests, approved rules)
and proposes a small set of scenarios, each with an explicit reason. Proposals are always passed
through `qa_sandbox.scenario.validate` before execution. The approved suite never depends on this.
"""
