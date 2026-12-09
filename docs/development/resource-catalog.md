# Resource catalog

| Type | Directory | Foundation example | Status |
| --- | --- | --- | --- |
| App | `resources/apps/` | Streamlit smoke application | Declarative |
| Job | `resources/jobs/` | Python smoke job | Declarative |
| Pipeline | `resources/pipelines/` | Convention example | Add per workload |
| Alert | `resources/alerts/` | Provisioning guidance | Add when schema is supported |
| Dashboard | `resources/dashboards/` | Provisioning guidance | Add per workload |
| Page | Repository-specific directory | Guidance only | Verify current CLI schema |
| Agent | Repository-specific directory | Guidance only | Verify current CLI schema |

Every type must have one of three outcomes: a supported example, an explicit
exception, or a documented statement that the pinned CLI does not expose the
resource. Agent and Page therefore cannot rely only on the table; their
adopting repository must record the applicable outcome.

Examples must not perform writes or invoke external actions unless a future spec
explicitly adds them.
