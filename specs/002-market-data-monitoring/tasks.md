---

description: "Task list for Market Data Monitoring"
---

# Tasks: Market Data Monitoring

**Input**: Design documents in `specs/002-market-data-monitoring/`

**Prerequisites**: `plan.md`, `spec.md`; use `research.md`, `data-model.md`,
`contracts/` and `quickstart.md` as canonical implementation references.

**Tests**: Include focused deterministic and integration tests because the
specification defines measurable test scenarios and the plan requires pytest.
Use fictional fixtures locally; reserve live provider, Databricks and model
checks for the authenticated `dev` target.

**Organization**: Tasks are grouped by the three prioritized user stories.

## Phase 1: Setup

**Purpose**: Prepare dependencies and feature package boundaries.

- [ ] T001 [P] Add pinned `yfinance` and FastAPI dependencies to an optional `market-data` extra, register the `api` package in the build configuration, and update `pyproject.toml` and `uv.lock`; verify the generic base install does not install the feature extra.
- [ ] T002 [P] Create the feature package entry points in `src/core/market_data/__init__.py`, `src/api/market_data/__init__.py`, `src/frontend/market_data/__init__.py` and `jobs/market_data/__init__.py`.

## Phase 2: Foundational

**Purpose**: Establish shared Databricks storage, deployment governance and
runtime configuration before implementing user stories.

- [ ] T003 Declare the `monitoramento_mercado` catalog, six required schemas, environment-specific settings and least-privilege runtime grants in `resources/catalogs/market-data.yml` and `resources/schemas/market-data.yml`.
- [ ] T004 Complete the webhook-destination and Unity Catalog function exception record, including accountable owner, reviewer, approval, creation date, review date and resolution condition, in `docs/development/resource-exceptions.md`; deployment must remain gated until it is approved.
- [ ] T005 Define non-secret environment configuration and separate deployment/runtime identity references for the feature in `resources/apps/market-data-api.yml` and `resources/jobs/market-data-bootstrap.yml`; read credentials only from approved secret storage.

**Checkpoint**: Shared catalog/schema governance and the deployment exception
are ready. Runtime identities have no workspace-admin grant.

## Phase 3: User Story 1 - Monitorar o mercado e detectar rompimentos (Priority: P1) - MVP

**Goal**: Collect and incrementally process configured Brazilian assets, detect
upper/lower breakouts, invoke the example catalog function idempotently and
deploy/run the complete monitoring cycle through a scheduled Bundle Job.

**Independent Test**: Using fictional fixtures for the ten configured symbols,
run the local processing path and verify immutable bronze extracts, current
deduplicated/ordered silver candles, correct 4-hour and closed 5-minute
indicator outputs, direction-specific events and idempotent function calls.
In authenticated `dev`, verify Bundle deployment and that the job evaluates
both alerts only after the pipeline succeeds; a pipeline failure skips both.

### Implementation

- [ ] T006 [US1] Implement the per-environment registry for exactly the ten FR-001 symbols and reject duplicate, malformed or non-`.SA` symbols before collection in `src/core/market_data/assets.py`, using the canonical rules for `ConfiguredAsset.symbol`, `ConfiguredAsset.display_name`, `ConfiguredAsset.active`, `ConfiguredAsset.valid_from`, `ConfiguredAsset.valid_to`, `ConfiguredAsset.config_version` and `ConfiguredAsset.enabled_intervals` in `specs/002-market-data-monitoring/data-model.md` (FR-001–FR-003).
- [ ] T007 [US1] Implement the Yahoo Finance `yfinance` collector for the five native intervals, capture requested history and provider-limit gaps, and append each extraction with its provenance to the bronze landing source in `jobs/market_data/collect.py`, using `ExtractionBatch.extraction_id`, `ExtractionBatch.symbol`, `ExtractionBatch.requested_interval`, `ExtractionBatch.provider`, `ExtractionBatch.requested_start`, `ExtractionBatch.requested_end`, `ExtractionBatch.fetched_at`, `ExtractionBatch.job_run_id`, `ExtractionBatch.task_run_id`, `ExtractionBatch.collector_version`, `ExtractionBatch.source_revision`, `ExtractionBatch.status`, `ExtractionBatch.raw_payload`, `ExtractionBatch.payload_hash`, `ExtractionBatch.error_code` and `ExtractionBatch.error_detail` from `specs/002-market-data-monitoring/data-model.md` (FR-004, FR-007, FR-008, FR-011).
- [ ] T008 [US1] Implement incremental silver normalization, correction versioning, ordering and quality handling in `src/core/market_data/candles.py`, using `Candle.symbol`, `Candle.interval`, `Candle.candle_start_utc`, `Candle.candle_end_utc`, `Candle.candle_start_local`, `Candle.open`, `Candle.high`, `Candle.low`, `Candle.close`, `Candle.volume`, `Candle.extraction_id`, `Candle.source_version`, `Candle.record_version`, `Candle.is_current` and `Candle.quality_status` from `specs/002-market-data-monitoring/data-model.md` (FR-006, FR-009, FR-010, FR-017).
- [ ] T009 [US1] Implement complete same-session 1-hour candle grouping and incomplete-remainder recording for derived 4-hour candles in `src/core/market_data/aggregates.py`, using `FourHourAggregate.symbol`, `FourHourAggregate.session_id`, `FourHourAggregate.block_start_utc`, `FourHourAggregate.block_end_utc`, `FourHourAggregate.source_candle_keys`, `FourHourAggregate.open`, `FourHourAggregate.high`, `FourHourAggregate.low`, `FourHourAggregate.close`, `FourHourAggregate.volume` and `FourHourAggregate.status` from `specs/002-market-data-monitoring/data-model.md` (FR-005).
- [ ] T010 [US1] Implement closed-candle 5-minute SMA and population-standard-deviation Bollinger calculations, including insufficient-history and zero-band magnitude handling, in `src/core/market_data/indicators.py`, using `IndicatorSnapshot.symbol`, `IndicatorSnapshot.candle_end_utc`, `IndicatorSnapshot.close`, `IndicatorSnapshot.sample_count`, `IndicatorSnapshot.sma_20`, `IndicatorSnapshot.stddev_population_20`, `IndicatorSnapshot.upper_band`, `IndicatorSnapshot.lower_band`, `IndicatorSnapshot.direction`, `IndicatorSnapshot.magnitude_percent`, `IndicatorSnapshot.magnitude_unavailable_reason`, `IndicatorSnapshot.rule_version` and `IndicatorSnapshot.data_quality_status` from `specs/002-market-data-monitoring/data-model.md` (FR-012–FR-017).
- [ ] T011 [US1] Implement stable upper/lower breakout event identity, active/cleared state transitions and the evidence snapshot in `src/core/market_data/breakouts.py`, using `BreakoutEvent.event_id`, `BreakoutEvent.symbol`, `BreakoutEvent.interval`, `BreakoutEvent.candle_end_utc`, `BreakoutEvent.direction`, `BreakoutEvent.price`, `BreakoutEvent.band_value`, `BreakoutEvent.magnitude_percent`, `BreakoutEvent.indicator_key`, `BreakoutEvent.rule_version`, `BreakoutEvent.state`, `BreakoutEvent.created_at`, `BreakoutEvent.cleared_at` and `BreakoutEvent.evidence_snapshot` from `specs/002-market-data-monitoring/data-model.md` (FR-018–FR-020).
- [ ] T012 [US1] Implement the collector landing, bronze-to-silver CDC and gold indicator pipeline with expectations and replay-safe change keys in `resources/pipelines/market-data.yml` and `src/core/market_data/pipeline_tables.py`; retain the canonical entity fields defined in `specs/002-market-data-monitoring/data-model.md` (FR-007–FR-017, FR-041).
- [ ] T013 [P] [US1] Declare the separate upper- and lower-band Databricks SQL Alert resources, paused independent schedules and shared webhook destination reference in `resources/alerts/market-data-upper.yml` and `resources/alerts/market-data-lower.yml` (FR-036, FR-044).
- [ ] T014 [P] [US1] Implement the authenticated SQL Alert webhook receiver, payload validation and durable idempotent inbox write in `src/api/market_data/webhooks.py`, using `AlertEvaluation.evaluation_id`, `AlertEvaluation.alert_id`, `AlertEvaluation.direction`, `AlertEvaluation.job_run_id`, `AlertEvaluation.evaluated_at`, `AlertEvaluation.state`, `AlertEvaluation.result_reference`, `WebhookDelivery.delivery_id`, `WebhookDelivery.alert_id`, `WebhookDelivery.evaluation_id`, `WebhookDelivery.direction`, `WebhookDelivery.state`, `WebhookDelivery.event_type`, `WebhookDelivery.received_at`, `WebhookDelivery.payload_hash`, `WebhookDelivery.processing_status`, `WebhookDelivery.attempt_count` and `WebhookDelivery.last_error` from `specs/002-market-data-monitoring/data-model.md` (FR-037, FR-049, FR-050).
- [ ] T015 [US1] Implement the versioned SQL example function and Bundle-invoked idempotent bootstrap for the function and webhook destination in `sql/market_data/example_event_function.sql` and `jobs/market_data/bootstrap_resources.py`; the function validates its inputs and returns the event ID without ticket side effects (FR-038, FR-047, FR-048).
- [ ] T016 [US1] Implement the post-alert inbox drain and reconciliation for all eligible events, direction mapping, retry/dead-letter handling and idempotent function invocation audit in `src/api/market_data/event_processor.py`, using `FunctionInvocation.invocation_id`, `FunctionInvocation.event_id`, `FunctionInvocation.delivery_id`, `FunctionInvocation.evaluation_id`, `FunctionInvocation.function_name`, `FunctionInvocation.function_version`, `FunctionInvocation.status`, `FunctionInvocation.result_event_id`, `FunctionInvocation.attempted_at` and `FunctionInvocation.completed_at` from `specs/002-market-data-monitoring/data-model.md` (FR-037–FR-040, FR-045, FR-049, FR-050).
- [ ] T017 [US1] Declare the scheduled Databricks Job, collector-to-pipeline-to-upper/lower-alert-to-drain dependencies, five-minute default schedule, overlap prevention and per-cycle audit in `resources/jobs/market-data.yml`, using `JobExecution.job_run_id`, `JobExecution.target`, `JobExecution.source_revision`, `JobExecution.artifact_id`, `JobExecution.started_at`, `JobExecution.finished_at`, `JobExecution.collector_status`, `JobExecution.pipeline_status`, `JobExecution.upper_alert_status`, `JobExecution.lower_alert_status`, `JobExecution.callback_drain_status` and `JobExecution.failure_detail` from `specs/002-market-data-monitoring/data-model.md` (FR-042–FR-046).
- [ ] T018 [US1] Wire all feature resources, per-target variables, permissions and bootstrap dependencies into the existing Bundle deployment flow in `databricks.yml`, `resources/apps/market-data-api.yml`, `resources/apps/market-data-ui.yml` and `resources/jobs/market-data-bootstrap.yml`; require the deployment-only admin identity for webhook provisioning and never grant it to runtime identities (FR-035, FR-047, FR-048).
- [ ] T019 [US1] Add deterministic tests for symbol validation, provider payload capture, incremental deduplication/corrections, 4-hour boundaries, closed-candle indicators, both breakout directions and replay idempotency in `tests/unit/market_data/test_ingestion.py` and `tests/unit/market_data/test_indicators.py`.
- [ ] T020 [US1] Add contract and authenticated-dev integration scenarios for webhook durability/re-delivery, function success/failure, both alert resources, Bundle deployment and pipeline-before-alert job gating in `tests/contract/market_data/test_alert_webhook.py` and `tests/integration/market_data/test_monitoring_cycle.py`.

## Phase 4: User Story 2 - Obter uma decisão explicável do modelo (Priority: P2)

**Goal**: Evaluate each eligible alert with the configured Haiku endpoint,
validate and durably record structured decisions (including negative and
invalid outcomes), and expose recommendations without allowing them to execute
actions.

**Independent Test**: Submit fixture alerts to a stubbed model adapter and
verify that only contract-valid responses become recommendations; invalid
responses, model errors and `open_ticket=false` decisions are recorded and
cause no external action.

### Implementation

- [ ] T021 [P] [US2] Implement strict decision parsing, evidence-reference checks and rejection of invalid or incomplete model output in `src/core/market_data/decision_contract.py`, using `ModelDecision.decision_id`, `ModelDecision.event_id`, `ModelDecision.validation_status`, `ModelDecision.open_ticket`, `ModelDecision.reason`, `ModelDecision.confidence`, `ModelDecision.risk_factors`, `ModelDecision.evidence`, `ModelDecision.model_endpoint`, `ModelDecision.response_model`, `ModelDecision.served_entity`, `ModelDecision.model_version`, `ModelDecision.endpoint_config_version`, `ModelDecision.contract_version`, `ModelDecision.rules_version` and `ModelDecision.created_at` from `specs/002-market-data-monitoring/data-model.md` (FR-022–FR-025).
- [ ] T022 [P] [US2] Implement the Databricks Haiku serving adapter and capture only endpoint/model/version metadata actually returned by the configured endpoint in `src/api/market_data/model_client.py` (FR-021–FR-023).
- [ ] T023 [US2] Integrate the validated model call into eligible event processing and persist every valid, negative, invalid and failed decision with alert/event correlation in `src/api/market_data/decision_service.py` and `src/api/market_data/event_processor.py` (FR-020–FR-025).
- [ ] T024 [US2] Add authenticated, read-only decision and evidence views to the monitoring application in `src/frontend/market_data/decisions.py` and `resources/apps/market-data-ui.yml` (FR-024–FR-028).
- [ ] T025 [US2] Add deterministic tests for valid, negative, malformed, incomplete, out-of-range-confidence, unsupported-evidence and model-error responses in `tests/unit/market_data/test_decisions.py` and `tests/contract/market_data/test_model_decision.py`.

## Phase 5: User Story 3 - Aprovar e abrir tickets de forma controlada (Priority: P3)

**Goal**: Let an authenticated approver review recommendations under policy,
create one correlated ticket through a separate adapter, and record read-only
agent recommendations without permitting agent actions.

**Independent Test**: With a fixture-backed valid decision, verify that an
authorized human approval creates one correlated ticket, retry returns that
ticket, missing/expired approval makes no external call, and agent analysis
cannot change ticket state or perform actions.

### Implementation

- [ ] T026 [P] [US3] Implement policy eligibility, authenticated approver checks, approval scope/validity and immutable approval audit in `src/core/market_data/approval_policy.py`, using `Approval.approval_id`, `Approval.decision_id`, `Approval.approver_identity`, `Approval.policy_version`, `Approval.outcome`, `Approval.scope`, `Approval.valid_from`, `Approval.valid_until` and `Approval.created_at` from `specs/002-market-data-monitoring/data-model.md` (FR-026, FR-027, FR-030, FR-031).
- [ ] T027 [P] [US3] Implement the separate ticket-system adapter with stable alert/decision idempotency, existing-ticket reconciliation and auditable outcomes in `src/api/market_data/ticket_adapter.py`, using `Ticket.ticket_id`, `Ticket.event_id`, `Ticket.decision_id`, `Ticket.title`, `Ticket.summary`, `Ticket.status`, `Ticket.idempotency_key`, `Ticket.created_at`, `Ticket.updated_at` and `Ticket.application_audit_reference` from `specs/002-market-data-monitoring/data-model.md` (FR-028–FR-031).
- [ ] T028 [US3] Implement authenticated ticket listing/detail and decision approval endpoints that call the policy before the ticket adapter, returning existing tickets on retries in `src/api/market_data/ticket_routes.py` and `src/api/market_data/approval_service.py` (FR-026–FR-031).
- [ ] T029 [US3] Implement ticket review, approval/rejection and read-only agent analysis views, recording recommendation evidence without agent state changes or actions in `src/frontend/market_data/tickets.py` and `src/api/market_data/recommendations.py`, using `AgentRecommendation.recommendation_id`, `AgentRecommendation.ticket_id`, `AgentRecommendation.agent_identity`, `AgentRecommendation.model_version`, `AgentRecommendation.evidence_references`, `AgentRecommendation.recommendation_text`, `AgentRecommendation.validation_status` and `AgentRecommendation.created_at` from `specs/002-market-data-monitoring/data-model.md` (FR-028, FR-030, FR-035).
- [ ] T030 [US3] Add deterministic tests for policy denial, approval identity/scope/expiry, ticket idempotency and audit correlation, plus an agent read-only permission test, in `tests/unit/market_data/test_ticket_policy.py` and `tests/integration/market_data/test_ticket_approval.py`.

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Complete operational documentation and verify the full
specification's deployment, retention, reliability and security requirements.

- [ ] T031 Implement five-year append-only retention enforcement, deny premature deletion/purge, and preserve correlation while related records remain active in `sql/market_data/retention_policy.sql` and `jobs/market_data/bootstrap_resources.py`; apply the policy to bronze, silver, gold, alert, decision and audit records (FR-033, FR-034).
- [ ] T032 Update `specs/002-market-data-monitoring/quickstart.md` and `docs/development/resource-exceptions.md` with implemented commands, provider one-minute history limitation, approval gates, identity requirements, retry/reconciliation behavior and promotion/rollback evidence.
- [ ] T033 Run the complete local validation and authenticated `dev` Bundle validation/integration scenarios in `specs/002-market-data-monitoring/quickstart.md`; verify retention/correlation, no secret leakage, no concurrent cycles, unchanged-artifact promotion gates and measurable outcomes SC-001–SC-016.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; T001 and T002 can run in parallel.
- **Foundational (Phase 2)**: Depends on Setup. The exception approval in T004
  gates any deployment requiring the webhook or function bootstrap.
- **User Story 1 (Phase 3)**: Depends on the shared package/configuration setup
  and catalog/schema foundation. It is the MVP and produces the events used by
  subsequent stories.
- **User Story 2 (Phase 4)**: Depends on the event contract and processing
  path from US1; it can be independently validated with fixture events.
- **User Story 3 (Phase 5)**: Depends on valid persisted decisions from US2;
  it can be independently validated with fixture decisions.
- **Polish (Phase 6)**: Depends on all stories selected for release.

### User Story Dependencies

- **US1 (P1)**: Starts after Phase 2; no dependency on later stories.
- **US2 (P2)**: Consumes eligible US1 alert events; fixture-based independent
  validation remains possible.
- **US3 (P3)**: Consumes valid US2 decisions; fixture-based independent
  validation remains possible.

### Safe Parallel Opportunities

- Setup: T001 and T002.
- US1: T013 (two alert resource declarations) and T014 (webhook receiver) can
  proceed in parallel once the shared webhook contract and resource IDs are
  agreed; T019 and T020 are validation work after their relevant implementations.
- US2: T021 (pure validator) and T022 (serving adapter) use separate files and
  can proceed in parallel; T025 follows both and the decision service.
- US3: T026 (policy) and T027 (ticket adapter) use separate files and can
  proceed in parallel; T028 integrates them, and T030 validates the flow.

## Parallel Execution Examples

```text
US1 after shared contracts are fixed:
  T013 resources/alerts/market-data-upper.yml + market-data-lower.yml
  T014 src/api/market_data/webhooks.py

US2:
  T021 src/core/market_data/decision_contract.py
  T022 src/api/market_data/model_client.py

US3:
  T026 src/core/market_data/approval_policy.py
  T027 src/api/market_data/ticket_adapter.py
```

## Implementation Strategy

### MVP First

1. Complete Setup and Foundational phases, including the approved exception
   record before any remote provisioning.
2. Complete US1 and validate a fixture-backed cycle; in `dev`, deploy through
   the Bundle and prove pipeline success gates both alert evaluations.
3. Stop at the US1 checkpoint if an operational monitoring MVP is sufficient;
   the example function remains a confirmation-only boundary, not a ticket
   action.

### Incremental Delivery

1. Deliver US1: ingestion, indicators, two alerts, durable webhook processing,
   example function and scheduled Bundle Job.
2. Add US2: Haiku decision validation, provenance, persisted outcomes and
   read-only decision views.
3. Add US3: approval policy, idempotent ticket integration, ticket UI and
   read-only agent recommendations.
4. Complete cross-cutting validation and promote the same approved artifact
   through `dev`, `staging` and `prod`.

## Notes

- Every task uses the required checkbox, sequential ID, optional `[P]`, story
  label for story phases and at least one concrete file path.
- `data-model.md` is canonical for entity fields and constraints; implementing
  tasks explicitly cite every entity field defined for the feature.
- Do not add manual workspace setup as a fallback for any Bundle resource.
- Do not grant workspace-admin to runtime identities or allow decisions/agents
  to bypass policy and human approval.
