# Upgrades and changelog

Update one compatibility axis at a time. Record the previous and new version,
breaking changes, migration procedure, validation evidence and rollback command
in the change description and release notes.

An upgrade is accepted only after clean checkout, lockfile installation, tests,
lint, typing and Bundle schema checks pass. Runtime upgrades additionally require
the owner of each affected workload to validate that workload in `dev`.
