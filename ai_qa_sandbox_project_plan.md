# AI QA Sandbox for Pull Requests

## Project brief

Build an open-source, self-hosted QA tool that rehearses a pull request before it reaches production. It runs a copy of the currently deployed build and the proposed merge build in separate, disposable test environments. It exercises both with the same scenarios and sends QA a report showing what changed, what broke, what evidence was collected, and how to reproduce each finding.

The project targets regressions that can slip through an existing CI suite, such as duplicated side effects, failures on older database records, and incorrect behavior when requests arrive out of order. The main question is whether an AI-assisted testing workflow can find more of these regressions while keeping false alarms and review time low.

The AI acts as a tester with read-only access to source and requirements. It proposes scenarios and helps explain results. The software validates the scenarios, runs them, and records the evidence. Developers own code changes, QA owns expectations and reusable tests, and the existing CI/CD workflow owns builds and deployment. The same workflow applies to PRs written by people or coding agents.

## Installation and ownership

**Install once per team or local runner.** The team operates the open-source software in its own environment. It chooses a model, sets run limits, and controls access to results. Routine PR testing happens automatically after the repository is connected.

**Connect each repo once.** The team identifies how to obtain the deployed build and merge candidate, start the application, load synthetic test data, and find the API spec, existing tests, and accepted business rules. Setup should reuse information already in the repo or CI wherever possible and ask for missing details. The configuration is reusable across PRs. The team updates it when the app's startup process, build inputs, or requirements change.

**Bring your own model.** Users can connect a hosted model endpoint using their own API credentials and billing, or select a locally running Ollama model. Hosted calls go directly to the configured provider from the team's installation. API credentials stay with that installation and outside the application being tested. With a hosted model, teams choose which repo context they allow the software to send. With a local Ollama model, that context stays within the team's environment. The approved regression suite and evidence collection also work with AI disabled or temporarily unavailable. The report shows when exploratory testing was skipped.

## What happens on a pull request

### 1. Identify the two builds

The baseline is the exact build currently deployed, identified by a release or build reference. The candidate is what the team's CI would produce from the proposed merge. The report records both build references and ties its results to that candidate. If the PR changes after the run, the latest candidate needs its own result.

Production may be behind the target branch. A difference against the deployed build then shows what might change at deployment, and it may include changes already present on the target branch. When attribution matters, rerun the finding against the target-branch build. If that check is unavailable, report the difference without assigning it to the PR.

### 2. Prepare repeatable staging conditions

Start both builds with equivalent initial data and relevant settings. Give each build its own database and test credentials. Replace services such as payments and email with test substitutes whose responses and side effects can be inspected. Use versioned synthetic data that represents both fresh and older records. The candidate has access only to the disposable test environment and its test dependencies. Live production traffic, credentials, and databases stay outside the run.

Where the change includes a migration, seed the older schema first and then run the candidate's migration. This exercises the upgrade path that fresh database setup can miss. Reset state between independent scenarios and preserve state within a scenario when it represents a real sequence of actions. Clean up the disposable environments after collecting the results.

### 3. Select and validate tests

Run the team's approved regression scenarios. For exploratory testing, show the model the PR description, acceptance criteria, relevant changes, affected routes or callers where known, the API spec, nearby tests, and approved business rules. Ask it to propose a small set of cases with an explicit reason for each. A change to payment retries, for example, can lead to scenarios for duplicate callbacks, a delayed callback, or a retry after a timeout.

Each proposed case should describe the starting state, actions, and expected result or comparison. The runner checks that it can execute the actions with the available test facilities. For example, it checks request structure against the relevant API contract and confirms that required fixtures exist. An existing contract can also be used to exercise an endpoint the candidate intentionally or accidentally removes. Malformed plans, missing fixtures, and unavailable test facilities are recorded as cases that could not run.

### 4. Execute and interpret the results

Run the same approved or validated scenario against each build from equivalent state. Check both visible responses and relevant side effects. A successful HTTP response can still conceal a duplicate invoice, a missing record, or an incorrect state transition.

Use approved rules and PR acceptance criteria to judge behavior. The deployed build is a reference for current behavior, and an approved rule provides the expected behavior. A candidate-only violation is evidence of a regression. A rule violated by both builds indicates an existing issue. An intended difference can be marked expected when the requirements support it. A difference with unclear intent goes to QA for review. Reproducing the issue provides stronger evidence, while intermittent behavior should be reported with the number of failures and attempts.

### 5. Give QA a useful report

Put the outcome and confirmed findings first. For each finding, show the expected behavior and where the expectation came from, observed behavior on each build, affected workflow, relevant evidence, and the steps to rerun it. Group multiple symptoms of the same failure when the evidence supports doing so. Keep longer logs available for investigation and omit credentials or sensitive values from shared results.

The summary shows which scenarios and workflows were tested, which checks failed or were skipped, and which areas lacked coverage or instrumentation. QA can replay a finding against the recorded builds and fixtures. For flaky or timing-sensitive cases, the report includes the request sequence, concurrency or timing settings, and observed frequency. QA can approve a new scenario for the reusable suite or update it when the intended behavior changes.

| Report status | What QA should read from it |
| --- | --- |
| Passed | The scenario ran and met its declared expectations. |
| Regression | The candidate violated an approved expectation that the baseline met. |
| Existing issue | Both builds violated the same approved expectation. |
| Expected change | The observed difference matched the PR's approved intent. |
| Needs review | A meaningful difference was observed and the available evidence leaves its intent or cause unclear. |
| Could not run | The plan, fixture, or test environment prevented the scenario from being evaluated. |
| Skipped | A case or exploratory pass was omitted, with the reason recorded. |

A candidate that fails to start in a working environment is itself a finding. A shared runner or dependency outage is a test environment failure. Those outcomes should be distinguishable in the report.

## How the project addresses the identified issues

| Issue | Planned response |
| --- | --- |
| **Missed bugs** | Show the scenarios and endpoints actually exercised, as well as skipped areas. Include changed-line coverage when instrumentation is available. A passing report applies to the checks that completed. |
| **Poor test selection** | Ground the model in the diff, affected routes and callers, API contracts, existing tests, and requirements. Keep approved checks for important workflows in the reusable suite so they run regardless of the model's suggestions. |
| **Unrealistic test data** | Maintain versioned synthetic fixtures for older formats, missing values, duplicates, and relevant state transitions. Start both builds from equivalent records, including records created before the proposed change. |
| **Invalid scenarios** | Validate the proposed actions, request shape, fixture needs, and observable expectations before execution. Record invalid or unexecutable cases separately from application failures so QA can see how much exploratory work was usable. |
| **Both versions are wrong** | Run approved business checks independently against each build. For example, a rule that permits one invoice per payment flags duplicate invoices even if both builds produce them. |
| **Timing bugs** | Allow explicit retries, duplicates, concurrent requests, delays, and out-of-order events. Repeat sensitive cases within a run budget and report the failure frequency and conditions. |
| **Slow or expensive runs** | Keep a short approved suite on every PR. Reuse unchanged builds and fixture preparation, cap exploratory runtime and model usage, and move longer suites to on-demand or scheduled runs. Report when limits end exploration. |
| **Reports that take too long to read** | Lead with confirmed regressions, group related symptoms, and give QA the evidence and replay steps next to each finding. Put raw logs and full run details behind the summary. |
| **Stale saved scenarios** | Version approved scenarios alongside their business rules. Have QA review additions and update or retire scenarios when a requirement changes. Preserve the scenario version in each historical report. |

## Worked example

A PR changes how an order service handles payment callbacks. The normal CI suite passes. The sandbox creates the same unpaid order in both environments and sends the same successful callback twice. Both builds return HTTP 200 for both requests.

The deployed build creates one invoice. The merge candidate creates two. The team's approved rule allows one invoice for that payment, so the report flags a regression. It records the starting order, both requests, and the resulting invoice records for each build. QA can rerun the case after the fix and approve it as a permanent regression scenario.

## First usable version

1. **Prove the core workflow.** Use one Dockerized HTTP API backed by PostgreSQL. Run a small approved suite on the deployed and candidate builds, compare responses and database state, publish an advisory GitHub PR report, and replay a failure from saved inputs.
2. **Add AI-assisted test selection.** Support one hosted provider and local Ollama through the same workflow. Compare the model's proposed scenarios with the approved suite and record invalid suggestions, exploratory timeouts, and useful cases.
3. **Evaluate before making merge decisions.** Test historical buggy PRs, known-good PRs, and PRs that deliberately change behavior. Start by giving QA a report to review. Teams can decide whether reliable, approved checks should become required merge checks.

## How we will know it works

Run the same PRs against the same fixtures and builds in three conditions. Start with the existing approved suite, add AI scenarios based on the diff alone, then add AI scenarios grounded in API contracts, relevant tests, and business rules. Keep the model and budget fixed when comparing the two AI conditions. Repeat the evaluation with a local model to see how much the workflow contributes across model choices.

Measure the number of confirmed regressions caught beyond the existing suite, how many known-good changes are incorrectly flagged, how often generated scenarios are valid and runnable, and how much time QA spends triaging the results. Record overall run time and hosted-model usage alongside those measurements. A useful first result is a regression the tool catches beyond existing CI that QA can reproduce from the report and save as a test for future PRs.
