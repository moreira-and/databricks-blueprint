# Security

Deployment and execution use separate service principals where the platform
supports separation. Grant least privilege for Unity Catalog, integrations and
resource operations. The `admins` group is the foundation's default owner and
must be replaced by a dedicated group when adopting the blueprint.

The `deployment_identity` and `execution_identity` variables must resolve to
different principals in staging and production. If a platform limitation makes
separation inapplicable, record an exception with owner, approval and review
date. User authentication through the local `DEFAULT` profile is not a
substitute for a production execution identity.

Never commit PATs, client secrets, private keys, corporate data or raw prompts.
Authentication is stored in the user CLI cache or CI secret store. Agent input,
tool output and webhook payloads are untrusted data. External actions require a
separate policy and human approval.
