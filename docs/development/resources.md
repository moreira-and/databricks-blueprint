# Resource conventions

Resources live in a directory matching their Bundle type. Keep one cohesive
resource per YAML file. A file must make the following clear:

- stable identifier and readable name;
- purpose or description;
- owner represented by permissions and tags where the resource schema permits;
- dependencies and target restrictions;
- minimum permissions.

Use `kebab-case` filenames and stable `snake_case` Bundle identifiers. Use the
administrator group only when it is the intended owner; workloads should prefer
the least-privileged dedicated group. Do not place secrets, organization IDs or
workspace URLs in resource files.

The root manifest owns discovery. Never add a resource outside `resources/` or
change the recursive include to a named list of files.
