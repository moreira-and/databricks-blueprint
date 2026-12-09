# Compatibility

The foundation currently certifies Python 3.12+, uv 0.13.13 and Databricks CLI
1.30.0. Runtime versions are selected by future workload specs and must remain
compatible with their libraries.

Compatibility upgrades require:

1. a dedicated change describing the motivation;
2. lockfile regeneration;
3. clean local checks and Bundle schema validation;
4. authenticated validation for affected targets;
5. rollback instructions and changelog entry.
