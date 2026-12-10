# Data Model: Market Data Monitoring

## Conventions

- Catalog: `monitoramento_mercado`.
- Schemas: `bronze`, `silver`, `gold`, `alertas`, `decisoes`, `auditoria`.
- All event timestamps are stored as UTC instants; candle presentation uses
  `America/Sao_Paulo`.
- Raw extracts and audit/decision records are append-only and immutable for at
  least five years. No automatic purge occurs during that period.
- Stable identifiers are generated from business keys, not task run IDs alone.
  Run IDs are retained for provenance but replaying a run must not change event
  identity.
- Physical schemas may add nullable, backwards-compatible metadata fields.
  Changes to identity, status transitions or required contract fields require
  a coordinated schema version.

## Entities

### ConfiguredAsset

Represents one enabled or retired monitored security.

| Field | Type | Rule |
| --- | --- | --- |
| `symbol` | string | Primary key; unique, uppercase, `.SA` suffix |
| `display_name` | string | Human-readable name |
| `active` | boolean | Whether future collection is enabled |
| `valid_from`, `valid_to` | timestamp? | Configuration validity interval |
| `config_version` | string | Version of the asset-list configuration |
| `enabled_intervals` | array[string] | Subset of requested intervals |

The active target list starts with the ten symbols in FR-001. Removing an asset
stops future collection but does not delete historical rows.

### ExtractionBatch (bronze)

One provider response or failed extraction attempt.

| Field | Type | Rule |
| --- | --- | --- |
| `extraction_id` | string | Stable identifier for provider request and execution |
| `symbol`, `requested_interval` | string | Asset and requested window |
| `provider` | string | `yahoo_finance` |
| `requested_start`, `requested_end` | timestamp? | Requested historical range |
| `fetched_at` | timestamp | UTC collection time |
| `job_run_id`, `task_run_id` | string | Execution provenance |
| `collector_version`, `source_revision` | string | Code provenance |
| `status` | enum | `SUCCEEDED`, `PARTIAL`, `FAILED`, `NO_DATA` |
| `raw_payload` | binary/json | Unmodified provider response when available |
| `payload_hash` | string | Detects identical payload replay |
| `error_code`, `error_detail` | string? | Sanitized failure context; no secrets |

The bronze business key includes extraction identity; repeated responses never
overwrite previous raw data.

### Candle (silver)

The latest normalized view and its immutable versions for a provider candle.

| Field | Type | Rule |
| --- | --- | --- |
| `symbol`, `interval`, `candle_start_utc` | string/string/timestamp | Logical key |
| `candle_end_utc`, `candle_start_local` | timestamp | End and local presentation |
| `open`, `high`, `low`, `close` | decimal | OHLC validation; prices are nonnegative |
| `volume` | decimal? | Null only when provider omits it |
| `extraction_id` | string | Bronze source reference |
| `source_version` | string | Provider/correction version |
| `record_version` | integer | Increasing version for corrections |
| `is_current` | boolean | Exactly one current version per logical key |
| `quality_status` | enum | `VALID`, `INCOMPLETE`, `REJECTED` |

Rows are ordered by candle start time, not ingestion time. Corrections create
new versions and preserve the original source reference.

### FourHourAggregate (silver)

Derived from four complete consecutive one-hour candles anchored at the
session open.

| Field | Type | Rule |
| --- | --- | --- |
| `symbol`, `session_id`, `block_start_utc` | string/string/timestamp | Logical key |
| `block_end_utc` | timestamp | Four-hour boundary |
| `source_candle_keys` | array[string] | Exactly four same-session one-hour keys when complete |
| `open`, `high`, `low`, `close`, `volume` | decimal | First open, max high, min low, last close, summed volume |
| `status` | enum | `COMPLETE` or `INCOMPLETE` |

Incomplete session remainder is recorded but not published as a 4-hour candle.

### IndicatorSnapshot (gold)

Indicators for a closed five-minute candle.

| Field | Type | Rule |
| --- | --- | --- |
| `symbol`, `candle_end_utc` | string/timestamp | Logical key with `rule_version` |
| `close` | decimal | Reference price |
| `sample_count` | integer | Exactly 20 for a valid result |
| `sma_20` | decimal? | Mean of current and prior 19 closed candles |
| `stddev_population_20` | decimal? | Population standard deviation, divisor 20 |
| `upper_band`, `lower_band` | decimal? | `sma_20 ± 3 × stddev_population_20` |
| `direction` | enum | `NONE`, `UPPER`, `LOWER`, `BOTH` |
| `magnitude_percent` | decimal? | `100 × abs(close - band) / abs(band)` |
| `magnitude_unavailable_reason` | string? | Required if corresponding band is zero |
| `rule_version` | string | Version of indicator and alert rules |
| `data_quality_status` | enum | Indicator/underlying candle quality |

Only closed candles participate. Equality with a band is a touch and is
classified in that direction.

### BreakoutEvent (alertas)

One new transition into a breakout state.

| Field | Type | Rule |
| --- | --- | --- |
| `event_id` | string | Stable key of symbol, interval, candle end, direction and rule version |
| `symbol`, `interval`, `candle_end_utc` | values | Source candle |
| `direction` | enum | `UPPER` or `LOWER` |
| `price`, `band_value`, `magnitude_percent` | decimal? | Evidence; magnitude may be unavailable only with reason |
| `indicator_key`, `rule_version` | string | Source and calculation version |
| `state` | enum | `ACTIVE`, `CLEARED` |
| `created_at`, `cleared_at` | timestamp? | Lifecycle instants |
| `evidence_snapshot` | json | Price, bands, recent state and data quality |

Repeated evaluation of an active state does not create another event. A state
clears only when price returns strictly inside both bands; a later transition
can create a new event.

### AlertEvaluation (alertas)

Records each Job-triggered evaluation of the upper or lower SQL Alert.

| Field | Type | Rule |
| --- | --- | --- |
| `evaluation_id` | string | Databricks evaluation identifier |
| `alert_id` | string | Resource ID of upper or lower alert |
| `direction` | enum | Maps resource to `UPPER` or `LOWER` |
| `job_run_id` | string | Job execution that requested evaluation |
| `evaluated_at` | timestamp | UTC |
| `state` | enum | `OK`, `TRIGGERED`, `ERROR` |
| `result_reference` | string? | Query/evaluation output reference |

SQL Alert task success is not equivalent to `TRIGGERED`; preserve the alert
evaluation state separately.

### WebhookDelivery (alertas)

Durable inbox record for a webhook state-change or repeat notification.

| Field | Type | Rule |
| --- | --- | --- |
| `delivery_id` | string | Idempotency key based on alert and evaluation identifiers |
| `alert_id`, `evaluation_id` | string | Source notification identifiers |
| `direction` | enum | Resolved from managed alert ID |
| `state`, `event_type` | string | Validated payload state and event |
| `received_at` | timestamp | UTC |
| `payload_hash` | string | Deduplicates exact re-delivery |
| `processing_status` | enum | `RECEIVED`, `PROCESSING`, `PROCESSED`, `RETRY`, `DEAD_LETTER` |
| `attempt_count`, `last_error` | integer/string? | Retry audit |

The API acknowledges a delivery only after durable insertion. The processor
drains every eligible unhandled breakout in that direction, not just one row
from the notification.

### FunctionInvocation (auditoria)

One attempted call to the demonstrative catalog function.

| Field | Type | Rule |
| --- | --- | --- |
| `invocation_id` | string | Stable event ID plus function version |
| `event_id` | string | Unique per logical event and function version |
| `delivery_id`, `evaluation_id` | string | Trigger provenance |
| `function_name`, `function_version` | string | Catalog function provenance |
| `status` | enum | `SUCCEEDED`, `RETRY`, `FAILED` |
| `result_event_id` | string? | Must equal input ID on success |
| `attempted_at`, `completed_at` | timestamp | UTC |

Unique `event_id` handling makes callback redelivery and job retries safe.

### ModelDecision (decisoes)

Every model response, including negative decisions and validation failures.

| Field | Type | Rule |
| --- | --- | --- |
| `decision_id` | string | Stable ID for event and attempt |
| `event_id` | string | Breakout event reference |
| `validation_status` | enum | `VALID`, `INVALID`, `MODEL_ERROR` |
| `open_ticket` | boolean? | Present only for valid output |
| `reason` | string? | Model response |
| `confidence` | decimal? | Inclusive range 0–1 |
| `risk_factors`, `evidence` | array/json | Contract-validated structured lists |
| `model_endpoint`, `response_model` | string | Available response metadata |
| `served_entity`, `model_version` | string | Resolved endpoint/model configuration |
| `endpoint_config_version` | string? | Configuration snapshot/version |
| `contract_version`, `rules_version` | string | Schema and detection provenance |
| `created_at` | timestamp | UTC |

Invalid responses are persisted but cannot enter the approval flow.

### Ticket, Approval and AgentRecommendation

#### Ticket

| Field | Type | Rule |
| --- | --- | --- |
| `ticket_id` | string | Primary key |
| `event_id` | string | Required reference to the breakout event |
| `decision_id` | string | Required reference to the validated decision |
| `title` | string | Human-readable ticket title |
| `summary` | string | Human-readable ticket summary |
| `status` | string | Controlled by the authenticated application workflow; agents cannot change it |
| `idempotency_key` | string | Unique for the alert and decision pair |
| `created_at` | timestamp | UTC creation time |
| `updated_at` | timestamp | UTC update time |
| `application_audit_reference` | string | Reference to the application audit record |

#### Approval

| Field | Type | Rule |
| --- | --- | --- |
| `approval_id` | string | Primary key |
| `decision_id` | string | Required reference to the decision being approved |
| `approver_identity` | string | Authenticated human identity; required for a valid approval |
| `policy_version` | string | Version of the policy evaluated |
| `outcome` | enum | `APPROVED` or `REJECTED` |
| `scope` | string | Authorized action scope |
| `valid_from` | timestamp | UTC start of the approval validity interval |
| `valid_until` | timestamp | UTC end of the approval validity interval |
| `created_at` | timestamp | UTC approval time |

A ticket can be created only for an `APPROVED` outcome whose scope and validity
interval satisfy the active policy.

#### AgentRecommendation

| Field | Type | Rule |
| --- | --- | --- |
| `recommendation_id` | string | Primary key |
| `ticket_id` | string | Required reference to the ticket |
| `agent_identity` | string | Identity of the agent that produced the recommendation |
| `model_version` | string | Model version available for the recommendation |
| `evidence_references` | array[string] | References to the evidence considered |
| `recommendation_text` | string | Untrusted recommendation content |
| `validation_status` | string | Validation result recorded for the recommendation |
| `created_at` | timestamp | UTC |

Recommendations are read-only; agents cannot update ticket state or execute
actions.

### JobExecution (auditoria)

One scheduled cycle, including collector, pipeline, upper/lower alert tasks,
callback drain outcome and source revision.

| Field | Type | Rule |
| --- | --- | --- |
| `job_run_id` | string | Databricks run ID |
| `target`, `source_revision`, `artifact_id` | string | Deployment provenance |
| `started_at`, `finished_at` | timestamp | UTC |
| `collector_status`, `pipeline_status` | enum | Task results |
| `upper_alert_status`, `lower_alert_status` | enum | `SUCCEEDED`, `FAILED`, `SKIPPED` |
| `callback_drain_status` | enum | `SUCCEEDED`, `FAILED`, `SKIPPED` |
| `failure_detail` | string? | Sanitized diagnostic |

Overlapping cycles are prevented by the Job configuration and recorded as
skipped rather than starting duplicate work.

## Relationships and lifecycle

```text
ConfiguredAsset
  └── ExtractionBatch (immutable bronze)
       └── Candle versions (silver, one current version per logical candle)
            ├── FourHourAggregate (derived only from complete 1h blocks)
            └── IndicatorSnapshot (closed 5m candle)
                 └── BreakoutEvent (upper/lower; active then cleared)
                      ├── AlertEvaluation → WebhookDelivery
                      │                     └── FunctionInvocation
                      └── ModelDecision
                            ├── Approval → Ticket
                            └── AgentRecommendation (read-only)

JobExecution correlates the collector, pipeline and both alert evaluations.
```

All event, decision, approval and function-call records retain the references
needed to reconstruct this chain for at least five years.
