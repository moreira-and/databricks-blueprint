# Troubleshooting

## Bundle validation reports the wrong CLI

Run `databricks version`. The repository requires 1.30.0. In VS Code, reload the
window after changing `databricks.overrideDatabricksCLIPath`.

## Resource is not discovered

Confirm its extension is `.yml`, it is below `resources/`, and the root manifest
still contains `resources/**/*.yml`.

## Target authentication fails

Run `databricks auth describe --profile DEFAULT`. A profile supplies
authentication; it does not represent a workspace group. Resource permissions
are configured separately through `group_name`.

## Production approval is missing

Protect the `production` GitHub environment and require an approved reviewer.
The foundation intentionally does not bypass this gate.
