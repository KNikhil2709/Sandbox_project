# Architecture

A run takes one pull request through five stages (see the project plan for the reasoning):

1. **Identify builds** – `config.BuildRefs` records the baseline (deployed) and candidate (merge) refs.
2. **Prepare environments** – `environments.Environment` starts each build with its own database,
   seeded from versioned fixtures, with test substitutes for payments/email.
3. **Select and validate tests** – approved scenarios come from `scenarios/`; AI-proposed ones come
   from `ai/`. Both pass through `scenario.validate()` before execution. Invalid cases become
   `Could not run`, never application failures.
4. **Execute and interpret** – `runner.run_scenario()` runs the same steps on both builds and
   collects responses plus side-effect queries. `compare.classify()` turns the two outcomes into a
   report status.
5. **Report** – `report.render_markdown()` leads with regressions, then everything else, with
   replay steps.

## Ownership boundaries

- The AI has read-only access to source and requirements; it only proposes scenarios.
- The runner validates, executes, and records evidence.
- QA owns approved scenarios and business rules (`scenarios/`, versioned with the repo).
- The team's CI owns building images; the sandbox only consumes build refs/images.

## Scenario format

See `scenarios/duplicate_payment_callback.yaml`. A scenario has a starting fixture, an ordered list
of HTTP steps (with optional `repeat` / `delay_ms` for timing cases), and `expectations`, which are
either response checks or SQL side-effect checks tied to a named business rule.
