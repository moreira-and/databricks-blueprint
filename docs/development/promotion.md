# Promotion

Promotion advances a previously validated immutable artifact:

`dev` → `staging` → `prod`

Record:

- `version`: immutable artifact identifier;
- `source_revision`: source commit;
- `validation_result`: required checks and their outcome;
- `validated_at`: UTC timestamp;
- approving authenticated identity;
- target and deployment outcome;
- rollback version.

Here, `prod` is the Databricks target and `production` is the protected GitHub
Environment. Production readiness requires approval in the latter; this
foundation records the procedure but performs no remote deploy. A future deploy
workflow must promote the artifact that passed prior checks rather than rebuild
it for `prod`.
