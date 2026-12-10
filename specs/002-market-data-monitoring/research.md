# Research: Market Data Monitoring

**Date**: 2026-12-10

## Decisions

### Bundle baseline and resource support

**Decision**: Keep Databricks CLI 1.30.0 and validate resources against its local schema.

**Rationale**: The repository pins exactly 1.30.0. The installed CLI reports
`v1.30.0`; its generated schema includes `alerts`, `apps`, `jobs`, `pipelines`,
`catalogs`, `schemas`, `alert_task` and `pipeline_task`. It has no resource
types for notification destinations or Unity Catalog functions.

**Alternatives considered**: Upgrade the CLI or manage only supported resources
declaratively. Upgrade is out of scope; leaving the webhook or function for
manual configuration conflicts with FR-047.

**Sources**:
- Repository: `databricks.yml` pins CLI 1.30.0; `.github/workflows/ci.yml`
  validates the Bundle schema.
- Local: `databricks version` and `databricks bundle schema`.
- [Declarative Automation Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Bundle job task types](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)

### Job sequencing and SQL Alerts

**Decision**: The scheduled Job runs a Python collector task, a pipeline task,
then two SQL Alert tasks. Alert schedules are paused; the Job tasks evaluate
the alerts independently of those schedules.

**Rationale**: The SQL Alert task is supported in the pinned schema and requires
an existing alert plus CAN RUN permission and a serverless or pro SQL warehouse.
It evaluates the alert query as part of the Job. Its task succeeds whether the
alert state is `TRIGGERED` or `OK`, so callback routing must use the alert
notification and persisted market events rather than treating task success as
the trigger.

**Alternatives considered**: Independently scheduled SQL Alerts would break the
required pipeline-before-alert ordering. Calling the function directly from an
alert query is not a documented notification/action capability and would make a
query carry an action side effect.

**Sources**:
- [SQL alert task for Jobs](https://docs.databricks.com/aws/en/jobs/tasks/alert)
- [SQL Alert task in Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types#alert-task)
- [Databricks SQL Alerts](https://docs.databricks.com/aws/en/sql/user/alerts/)

### Alert delivery, fan-in and notification destination

**Decision**: Use one shared authenticated webhook endpoint in a FastAPI
Databricks App. The endpoint durably records a delivery and returns promptly.
The scheduled Job's final task drains all pending deliveries/events for each
direction and forwards them to the example catalog function and model decision
flow.

**Rationale**: This avoids a Job task per alert and provides a fan-in path for
50+ alert notifications. SQL Alert webhooks describe alert state changes and
include alert/evaluation identifiers, state and timestamps. The App
acknowledges only durable inbox writes; the Job remains the orchestrator and
processes the inbox after evaluating both alerts. Notifications are
state-change driven; configure repeat notifications and/or a Bundle-managed
reconciliation path so newly eligible market events are not lost while an
aggregate alert remains `TRIGGERED`.

**Alternatives considered**: A Job task after every alert evaluation is simpler
for two alert resources, but does not scale as cleanly when alert count grows.
No documented native SQL Alert action calls a Unity Catalog function directly.

**Provisioning constraint**: The notification destination is a workspace
resource but not a Bundle resource in CLI 1.30.0. Its API says only workspace
admins can create, update or delete destinations, and webhook secrets are
write-only. The accepted design is a versioned, idempotent provisioning step
invoked through the Bundle deployment flow, with the deployment-only identity
temporarily assigned workspace-admin privileges. The runtime app/job identities
never receive this role. Record the resource exception, owner, approval and
review date before deployment; supply secrets from an approved secret store.

**Sources**:
- [SQL Alert webhook payload](https://docs.databricks.com/aws/en/sql/user/alerts/webhook-payload)
- [Create notification destination API](https://docs.databricks.com/api/notification-destinations/v1/create-notification-destination)
- [Bundle deploy and resource selection](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#deploy)
- Local CLI 1.30.0 schema has no notification-destination resource.

### Unity Catalog example function

**Decision**: Keep the function definition in versioned SQL and create/update it
through the Bundle-invoked bootstrap step. Grant the runtime identity only
`USE CATALOG`, `USE SCHEMA` and `EXECUTE` on the function.

**Rationale**: SQL supports user-defined scalar and table functions, but the
pinned Bundle schema has no function resource. The demonstrative function
returns the stable event identifier and performs no ticket action or other
external side effect.

**Alternatives considered**: Manual SQL editor creation violates FR-047.
Executing ticket side effects from a SQL function would bypass the policy and
human-approval boundary.

**Sources**:
- [CREATE FUNCTION](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-sql-function)
- Local CLI 1.30.0 schema has no Unity Catalog function resource.

### External market data collection

**Decision**: Run yfinance in a Python collector task before the declarative
pipeline. Append raw provider responses and extraction metadata to bronze;
the pipeline consumes that landing data and maintains silver/gold with CDC and
quality expectations.

**Rationale**: This keeps provider I/O and its retry/rate-limit behavior outside
the declarative table graph while preserving the pipeline's incremental
processing responsibility. Pin the yfinance dependency in the task environment.
Restricted serverless egress requires account-level allowlisting; validate
Yahoo and package-index destinations with the network owner. If the approved
compute cannot reach Yahoo, stop and resolve network access rather than silently
returning empty data.

**Alternatives considered**: Calling Yahoo inside pipeline table definitions
couples table refresh to external network availability and complicates
reprocessing. Replacing Yahoo/yfinance is not allowed by the spec.

**Operational caveat**: The yfinance project says it is unofficial and Yahoo's
public API is intended for personal use. Confirm the organization's terms and
authorization before production.

**Sources**:
- [yfinance project documentation](https://ranaroussi.github.io/yfinance/)
- [Databricks serverless network policies](https://docs.databricks.com/aws/en/security/network/serverless-network-security/manage-network-policies)
- [External dependencies in Lakeflow pipelines](https://docs.databricks.com/aws/en/ldp/developer/external-dependencies)
- [Serverless compute dependencies](https://docs.databricks.com/aws/en/compute/serverless/dependencies)
- [Incremental pipeline resource](https://docs.databricks.com/aws/en/dev-tools/bundles/resources#pipelines)

### Haiku model and decision provenance

**Decision**: The API app calls the preconfigured Databricks serving endpoint
for Haiku. Store the configured endpoint name, response model identifier,
served entity/model version, endpoint configuration version and UTC decision
timestamp as provenance; validate the returned JSON against the decision
contract before recording a recommendation.

**Rationale**: An endpoint alias or name alone may not identify which serving
configuration handled a request. Capture the available configuration snapshot
and response identifiers, not a hard-coded model version or unreturned internal
reasoning.

**Alternatives considered**: Hard-coding `model_version` or trusting only the
endpoint alias cannot reliably explain later decisions.

**Sources**:
- [Score foundation models](https://docs.databricks.com/aws/en/machine-learning/model-serving/score-foundation-models)
- [External models](https://docs.databricks.com/aws/en/machine-learning/foundation-models/external-models/)
- Repository constitution, principle 6: record available identifiers and
  decisions; do not claim access to hidden model reasoning.

## Environment gates to verify in `dev`

- Account/workspace tier and approved outbound policy permit only required
  Yahoo and package-index destinations; confirm Yahoo terms before production.
- The configured Haiku endpoint exists in the region and the runtime App
  identity can query it.
- The SQL warehouse is serverless or pro, alert task identities have CAN RUN,
  and App/Job identities have only the required catalog, schema, table and
  function privileges.
- The webhook destination bootstrap can create/update idempotently under the
  deployment-only admin identity and can supply its ID to the full Bundle
  deployment without writing secrets to workspace logs.
- The alert payload/retrigger behavior and App acknowledgment/retry behavior
  meet FR-049/FR-050 under duplicate, delayed and burst deliveries.
