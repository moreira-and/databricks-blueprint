# Contract: Foundation Configuration

## Manifest

The root manifest SHALL recursively include YAML files under `resources/` and
declare `dev`, `staging` and `prod` targets. Authentication fields are literals
because the pinned CLI resolves them before Bundle variable interpolation.

## Resource contract

Each resource file:

- declares one cohesive capability;
- has a stable bundle identifier;
- includes a human-readable purpose;
- identifies owner and minimum permissions;
- declares dependencies explicitly;
- uses shared tags and target parameters;
- produces no write or business side effect unless a future feature requires it.

Its canonical fields are `Resource.id`, `Resource.type`, `Resource.path`,
`Resource.purpose`, `Resource.owner`, `Resource.dependencies`,
`Resource.permissions`, `Resource.tags`, and `Resource.targets`.

## Target contract

Each target SHALL isolate workspace, catalog, schema, groups and identities
through parameters. Common configuration SHALL NOT contain organization-specific
identifiers or credentials except an explicitly documented local host/profile
limitation. Canonical fields are `Target.name`, `Target.mode`,
`Target.workspace`, `Target.catalog`, `Target.schema`,
`Target.deployment_identity`, and `Target.execution_identity`.

Production SHALL use distinct deployment and execution principals unless an
approved exception explains why separation is not applicable.

## Promotion contract

An accepted production promotion SHALL record:

- immutable artifact version;
- source revision;
- validation results;
- approving authenticated identity;
- target;
- deployment result;
- rollback version and procedure.

Canonical fields are `Artifact.version`, `Artifact.source_revision`,
`Artifact.validation_result`, and `Artifact.validated_at`. The `prod` target and
the `production` GitHub Environment are distinct names with distinct roles.

## Exception contract

Every exception SHALL define subject, reason, owner, approval, review date and
resolution condition. Expired exceptions SHALL block adoption until renewed or
resolved.

Canonical fields are `Exception.subject`, `Exception.reason`,
`Exception.owner`, `Exception.created_at`, `Exception.review_by`, and
`Exception.resolution`.
