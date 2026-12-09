# Data governance

Catalog, schema and layer names must be explicit and parameterized by workload.
Use predictable names, avoid environment names inside data identifiers, and
document retention, deletion and reprocessing periods in the owning spec.

Schema evolution must be backward compatible unless a coordinated migration is
approved. CDC workloads define primary change keys, sequencing, duplicate
handling and backfill boundaries before development starts. No production data
belongs in Git or local test fixtures.
