# Incremental data pipelines

Incremental workloads use declarative pipelines and CDC from development. The
workload spec must define:

- change key and ordering guarantees;
- quality expectations;
- idempotent reprocessing;
- backfill and late-arrival behavior;
- freshness, quality, failure and cost signals;
- clustering, partitioning, optimization and compaction choices based on data.

Imperative or batch-only processing is an exception. Its owner, reason, review
date and resolution condition must be registered.
