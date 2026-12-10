# Quickstart: Market Data Monitoring

This guide describes validation for the feature after implementation. Local
tests use fictional data and do not call Yahoo Finance, a model endpoint or a
ticket system.

## Prerequisites

- Python 3.12+, `uv` 0.13.13 and Databricks CLI 1.30.0.
- A Databricks AWS workspace and authenticated profile for the `dev` target.
- Approved external network access for the collector to Yahoo Finance and the
  package source used for its pinned dependencies.
- A configured Haiku serving endpoint available to the runtime identity.
- A deployment identity separate from runtime identities. The deployment
  identity receives workspace-admin only for the Bundle-invoked notification
  destination provisioning step.
- Formal approval and an active resource-exception record for the
  notification-destination and Unity Catalog function bootstrap.

## Local checks

```bash
uv sync --locked
uv run ruff check src jobs tests
uv run mypy src jobs tests
uv run pytest
databricks bundle schema > /dev/null
databricks bundle validate -t dev
```

Expected: all deterministic tests pass; the Bundle validates against CLI 1.30.0
without unknown-resource-field warnings; no test requires production data or
secrets.

## Contract and data validation

1. Validate sample callbacks against
   [`contracts/alert-webhook.schema.json`](./contracts/alert-webhook.schema.json).
2. Verify stable event IDs and both band directions against
   [`contracts/market-alert-event.schema.json`](./contracts/market-alert-event.schema.json).
3. Reject malformed or out-of-range model decisions using
   [`contracts/model-decision.schema.json`](./contracts/model-decision.schema.json).
4. Replay the same raw fixture, alert notification and function request. Expect
   one current silver candle per logical key, no duplicate breakout event,
   decision or invocation, and preserved bronze versions.
5. Test a partial four-hour session, an unfinished five-minute candle, a
   zero-valued band, a correction and a missing provider interval.

## Authenticated development integration

1. Verify the execution identity has only the required catalog, schema,
   warehouse, pipeline, app and model endpoint permissions. Confirm approved
   Yahoo egress and the workspace tier with the platform owner.
2. Deploy the app and inactive workflow resources using the repository's
   Bundle deployment workflow.
3. Run the versioned Bundle bootstrap step to create/update the example SQL
   function and shared webhook destination. It must use the deployment-only
   identity; secrets are read from secure storage and never printed.
4. Deploy the completed Bundle with the provisioned destination ID. Confirm
   the scheduled job is enabled only after all dependencies are available.
5. Run a development cycle with fixture-backed or approved test data:

   ```bash
   databricks bundle run market_data_monitor -t dev
   ```

6. Confirm the execution order: collector → pipeline success and gold
   freshness → upper and lower alert evaluations → durable webhook receipt →
   final job task drains pending events → example function confirmation. A failed
   collector/pipeline skips both alert tasks; one failed alert does not erase
   the other evaluation result.
7. Send a duplicate webhook and a burst of 50+ valid synthetic notifications.
   Expect durable acknowledgments, no lost eligible events, idempotent function
   invocations and traceable failures/retries.
8. Request a Haiku decision for a fixture alert. Confirm structured validation,
   captured endpoint/model configuration provenance and a durable negative
   decision when `open_ticket` is false. Confirm no ticket is created without a
   human approval.
9. Request agent analysis of a ticket. Confirm it records a recommendation but
   cannot change ticket status or execute an action.
10. Verify the audit chain by event ID and confirm all specified records remain
    immutable for five years.

Do not deploy to `staging` or `prod` until development checks, identity
separation, the formal resource exception, Yahoo terms/network approval,
rollback evidence and the production approval gate are complete. Promote the
same validated artifact between targets.
