# Implementation Plan: Market Data Monitoring

**Branch**: `002-market-data-monitoring` | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification in `specs/002-market-data-monitoring/spec.md`

## Summary

Deploy the market-data workload through the existing Databricks Bundle. A
scheduled job collects Yahoo Finance data for the configured Brazilian assets,
then runs the declarative Lakeflow pipeline to maintain bronze, silver and gold
data, and evaluates the two paused SQL Alert resources (upper and lower bands)
as job tasks. Alert state-change webhooks fan into a separately deployed API
app, which durably records deliveries. A final job task drains all eligible
unprocessed events, calls the demonstrative Unity Catalog function, evaluates
each event with the configured Haiku endpoint, and validates and records the
structured decision. The application presents decisions, supports
human-reviewed ticket management and read-only agent recommendations. No agent
or model decision opens a ticket without the approved policy and authenticated
human approval.

The shared webhook destination and Unity Catalog function are not resource
types in the pinned CLI 1.30.0 schema. A version-controlled, Bundle-invoked
bootstrap step provisions them; its deployment-only identity requires
workspace-admin rights for the destination API, as accepted in the spec. Runtime
identities remain separate and least-privileged.

## Technical Context

**Language/Version**: Python 3.12 for application and collector code; Databricks-managed Python environment for job and pipeline tasks.

**Primary Dependencies**: Databricks CLI/Bundle 1.30.0; Streamlit (existing UI); Databricks SQL Alerts v2, Lakeflow Declarative Pipelines, Unity Catalog, SQL Statement Execution and the configured Haiku serving endpoint. Keep feature-specific `yfinance` and FastAPI dependencies in an optional `market-data` project extra, installed only by the corresponding job/app runtime; the generic blueprint installation must not acquire them.

**Storage**: Unity Catalog `monitoramento_mercado`, with `bronze`, `silver`, `gold`, `alertas`, `decisoes` and `auditoria` schemas; Delta tables, append-only raw extracts and durable webhook inbox/outbox records. Minimum immutable retention is five years.

**Testing**: pytest with fictional market fixtures; Ruff and mypy; contract and idempotency tests; local `databricks bundle schema`; authenticated `databricks bundle validate -t dev`; separate authenticated development integration tests for provider egress, SQL Alerts, Apps, model endpoint and function invocation.

**Target Platform**: AWS Databricks workspace; Bundle targets `dev`, `staging` and `prod`; separate Streamlit UI and FastAPI webhook Apps; scheduled Databricks Job and declarative pipeline.

**Performance Goals**: Run the market cycle every five minutes by default. Keep the webhook receiver responsive by durably enqueueing before acknowledging; process callbacks asynchronously and idempotently in the job task following alert evaluation. Current workload has 10 assets and two aggregate alert resources; the shared ingress is designed to fan in 50+ alert notifications without creating a job task per notification. Ticket creation target remains 95% within five minutes after approval (SC-007).

**Constraints**:
- Do not upgrade the CLI baseline as part of this feature. Validate every Bundle resource against the checked-in 1.30.0 schema.
- Yahoo access requires approved outbound network access and may be throttled or changed by the provider. Do not broaden workspace egress; validate the required destinations with the account/network owner before integration testing.
- The yfinance project describes itself as unofficial and Yahoo's APIs as intended for personal use. Confirm organizational authorization and terms before production use.
- SQL Alert tasks require a serverless or pro SQL warehouse and CAN RUN permission. Their task status does not distinguish `TRIGGERED` from `OK`; the application uses the alert webhook payload and gold event state, not task success as a trigger signal.
- SQL Alert resources require a schedule. Pause their independent schedules and run evaluations through the Job's alert tasks; verify this exact behavior in the target workspace.
- The notification destination API requires a workspace admin and the pinned Bundle schema has no notification-destination resource. Provision it through a versioned Bundle-invoked bootstrap step with a deployment-only identity. Record the approved exception and review date before deployment.
- The Bundle schema has no Unity Catalog function resource. Create/update the demonstrative SQL function using a versioned SQL artifact in the Bundle-invoked bootstrap step.
- The deployment and runtime identities are distinct. Only the deployment identity receives temporary workspace-admin privileges for webhook provisioning; the API App and scheduled workload never receive that role.
- Store webhook credentials, provider settings and model endpoint configuration in approved secret/configuration stores, not Git or prompts.
- The workspace's actual network policy, Haiku endpoint availability and privileges are environment prerequisites and must be verified in `dev`; they are not inferred from local repository settings.

**Scale/Scope**: Ten configurable `.SA` assets; six requested intervals (`1min`, `5min`, `15min`, `1h`, derived `4h`, `1d`); 20-interval five-minute indicators; two upper/lower alert resources; 5-year minimum retention; future fan-in of 50+ alert notifications. No intraday history beyond Yahoo's current one-minute limit is promised.

## Constitution Check

### Pre-design gate

- **Boundaries and ownership — PASS**: Collector, rules, pipeline and alert resources remain team-owned. The product App begins at the delivered alert event and owns its processing, decision, ticket and audit records (Principle 1).
- **Trust, identity and side effects — PASS WITH CONTROL**: Stable event identity, durable inbox, validation, idempotency and separate deployment/runtime identities are mandatory. Agents only analyze/recommend; a human approval and policy gate any ticket action (Principles 2, 4 and 5).
- **Resource declaration — PASS WITH DOCUMENTED EXCEPTION**: Native App, Job, Pipeline, SQL Alert, catalog and schema resources are Bundle-managed. The webhook destination and SQL function are absent from CLI 1.30.0 resource types, so a versioned bootstrap step invoked by the Bundle is required. Register this exception with owner, reviewer, approval and review date in `docs/development/resource-exceptions.md`; no manual setup is allowed (Principle 9).
- **Least privilege — CONDITIONAL PASS**: The notification-destination API requires workspace-admin. Restrict it to a deployment-only identity and bootstrap operation; do not grant it to runtime identities. Revoke or disable the elevated role outside provisioning. Production rollout is blocked until the exception is reviewed and approved (Principle 4).
- **Incremental processing — PASS WITH DESIGN REQUIREMENTS**: Define stable change keys, ordering, data-quality expectations, late/corrected data behavior, idempotent replay, freshness and cost signals before implementation. Use declarative CDC in the pipeline; keep the external provider fetch in the preceding collector task (Principle 10).
- **Promotion and evidence — PASS**: Validate in `dev`; promote the same immutable artifact through `staging` and `prod`, with production approval and rollback evidence. No remote deployment is performed by this planning command (Principle 11).

**Gate result**: No unjustified architecture violation. The explicit deployment identity exception is accepted in the spec but must receive the repository's formal exception record and approval before any target deployment. The real provider egress and model endpoint remain development-environment verification gates.

## Project Structure

### Documentation (this feature)

```text
specs/002-market-data-monitoring/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── alert-webhook.schema.json
    ├── market-alert-event.schema.json
    ├── model-decision.schema.json
    ├── app-api.md
    └── catalog-function.md
```

### Source Code (repository root)

```text
resources/
├── alerts/
│   ├── market-data-upper.yml
│   └── market-data-lower.yml
├── apps/
│   ├── market-data-api.yml
│   └── market-data-ui.yml
├── jobs/
│   ├── market-data.yml
│   └── market-data-bootstrap.yml
├── pipelines/
│   └── market-data.yml
├── catalogs/
│   └── market-data.yml
└── schemas/
    └── market-data.yml

jobs/market_data/
└── collect.py
src/
├── core/market_data/       # Pure contracts, validation and indicator rules
├── api/market_data/        # Webhook, decision, ticket and UC adapters
└── frontend/market_data/   # Streamlit ticket and recommendation views
sql/market_data/
├── example_event_function.sql
└── retention_policy.sql
tests/
├── unit/market_data/
├── contract/market_data/
└── integration/market_data/
```

**Structure Decision**: Extend existing `src/core`, `src/api`, `src/frontend`,
`jobs`, `resources` and `tests` boundaries. Keep core independent of Databricks
SDKs, web frameworks and UI packages. Use separate Bundle App resources because
the current App command runs Streamlit and cannot also provide the webhook
HTTP API. The API app authenticates and persists incoming webhook deliveries;
the scheduled Job's final task drains the durable inbox and invokes the
function/model adapters under the execution identity. Keep the provider client
in a job task, not in declarative table definitions. Keep the SQL function
source alongside its versioned bootstrap deployment step.

### Post-design gate

- **Boundaries, contracts and idempotency — PASS**: Core rules remain pure;
  webhook, provider, serving endpoint and catalog operations are adapters.
  Delivery, event, decision and ticket identities are independent and stable.
- **Bundle and provisioning exception — PASS WITH APPROVED EXCEPTION**: Native
  resources stay in Bundle YAML; the destination/function bootstrap is
  version-controlled and Bundle-invoked. A formal exception record and
  deployment-only workspace-admin identity are mandatory before deploy.
- **Incremental pipeline and retention — PASS**: The CDC/change-key, replay,
  correction, quality, event-history and five-year retention requirements are
  explicit in the spec and data model.
- **Promotion and verification — PASS**: The quickstart separates local
  deterministic tests from authenticated dev integration and prevents
  staging/prod promotion before approval and evidence.

## Complexity Tracking

| Exception | Why Needed | Guardrail |
|-----------|------------|-----------|
| Bundle-invoked provisioning for webhook destination and SQL function | CLI 1.30.0 has no declarative Bundle resource types for either; notification destinations are workspace-admin-managed. | Version source and inputs; idempotent create/update; formal resource-exception record; deployment-only identity; secure secrets; review/expiry; no manual fallback. |
| Separate webhook API App | Existing Streamlit App serves UI only; SQL Alert webhook requires an HTTP receiver and the selected fan-in path must handle many notifications. | Keep one shared endpoint, validate and durably enqueue, restrict permissions, and keep it separate from core logic. |
