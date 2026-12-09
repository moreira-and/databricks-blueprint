# Reusing the blueprint

Copy the repository, replace the project name, and set Bundle variables for
workspace host, authentication profile and administrator group. Keep
organization-specific values in local authentication or CI environments.

Preserve:

- recursive `resources/**/*.yml` discovery;
- resource directories by type;
- the isolated `dev`, `staging`, and `prod` targets;
- the `core` import boundary;
- local checks that require no credentials.

Remove examples that the adopting repository does not use rather than moving
them into unrelated YAML files.
