# Resource exceptions

An unsupported declarative resource may use an explicit exception. The record
must contain:

- `subject`: affected capability or rule;
- `reason`: why the declaration cannot currently be used;
- `owner`: accountable group or person;
- `created_at`: creation date;
- `review_by`: mandatory review date;
- `resolution`: condition that removes the exception.

Approval must identify the reviewer. Expired exceptions block further adoption
until renewed or resolved. Batch or imperative data processing uses the same
record and must explain re-evaluation criteria.
