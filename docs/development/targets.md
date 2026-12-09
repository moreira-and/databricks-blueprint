# Target matrix

| Target | Purpose | Approval | Remote deployment in this spec |
| --- | --- | --- | --- |
| `dev` | Development and authenticated validation | Developer | No |
| `staging` | Pre-production validation | Designated reviewer | No |
| `prod` | Production promotion | Protected environment approval | No |

Here, `prod` is the Databricks target. The name `production` is reserved for the
protected GitHub Environment that approves production readiness.

All targets share the same Bundle and immutable artifact. CLI 1.30 resolves
workspace host and profile before Bundle interpolation, so those authentication
fields are literal. Catalog, schema, group and identity values remain
parameterized. Deployment and execution identities must differ in staging and
prod unless a reviewed exception applies.
