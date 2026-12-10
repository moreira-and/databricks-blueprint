# Catalog Function Contract

## Purpose

The example Unity Catalog function is a versioned, replaceable integration
boundary for a validated market alert. It confirms the stable event identifier
and performs no ticket creation or other external action.

## Signature

`monitoramento_mercado.alertas.accept_market_event(event_id STRING, symbol STRING, candle_time TIMESTAMP, direction STRING, rules_version STRING) RETURNS STRING`

## Input invariants

- `event_id` is the stable event identifier and the idempotency key.
- `symbol` is one configured uppercase `.SA` symbol.
- `candle_time` is the UTC candle-end instant for a closed five-minute candle.
- `direction` is `UPPER` or `LOWER`.
- `rules_version` identifies the indicator and breakout rules used.

## Behavior

- Return the exact `event_id` on valid input.
- Reject invalid or missing values; do not return a success-shaped fallback.
- Do not create a ticket, mutate alert state, or call an external system.
- The caller records invocation status, function version and result in the
  audit schema.
- Runtime callers receive only the Unity Catalog privileges required to use
  the catalog/schema and execute this function.

The function is created or updated from version-controlled SQL by the
Bundle-invoked provisioning step because CLI 1.30.0 has no function resource.
