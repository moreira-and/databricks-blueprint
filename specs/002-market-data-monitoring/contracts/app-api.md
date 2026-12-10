# Application Interfaces

## SQL Alert webhook receiver

`POST /api/v1/webhooks/databricks/sql-alerts`

- Accept the SQL Alert state-change payload in
  [`alert-webhook.schema.json`](./alert-webhook.schema.json).
- Require the configured webhook authentication credential. Credentials are
  provisioned from secure storage and are not present in the payload or Git.
- Validate the event type, alert resource ID, evaluation ID and state; map only
  the two managed alert IDs to `UPPER` or `LOWER`.
- Insert the delivery into the durable inbox idempotently before returning a
  success response. Duplicate delivery IDs return success only after confirming
  the original durable record.
- Process asynchronously in the scheduled Job after the alert tasks. A failure
  to persist returns a failure response so the sender can retry; do not
  acknowledge an unpersisted notification.
- The processor drains all unprocessed eligible events for that direction, not
  only the event that caused the state transition. A periodic retrigger or
  other Bundle-managed reconciliation covers events arriving while an alert
  remains triggered.

## Ticket and recommendation UI API

- `GET /api/v1/tickets`: list tickets with bounded pagination and status filters.
- `GET /api/v1/tickets/{ticket_id}`: retrieve ticket, linked alert, validated
  model decision and audit references.
- `POST /api/v1/tickets/{ticket_id}/analysis`: request and record an agent
  analysis/recommendation. It cannot change ticket state or execute actions.
- `POST /api/v1/decisions/{decision_id}/approval`: authenticated human approval
  or rejection under the configured policy. Ticket creation is allowed only
  after a valid approval and is idempotent by alert and decision.

All UI endpoints require authenticated workspace users and enforce role-based
access. Agent input/output is untrusted and recommendations are stored as
recommendations, not actions.

## Model decision

The app calls the configured Haiku serving endpoint and validates the response
against [`model-decision.schema.json`](./model-decision.schema.json) before
displaying or storing an actionable recommendation. `model_version` contains
the resolved endpoint/model and available configuration-version provenance;
the deployment does not hard-code an assumed model version.
