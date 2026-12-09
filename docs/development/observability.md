# Observability

Resources should use tags for owner and environment. Executions must expose a
correlation identifier, source revision, target and immutable artifact.

Minimum signals:

- job or app failure;
- last successful execution;
- incremental data freshness;
- quality expectation failures;
- execution cost and duration.

Unexpected failures are alerts, not silent defaults. Agents and models must
record available identifiers and decisions without claiming access to internal
reasoning that was not returned.
