# Rollback

Before promotion, record the previous approved artifact as the rollback target.
A rollback:

1. stops or cancels the failed promotion when possible;
2. identifies the known-good immutable artifact;
3. redeploys that artifact using the same target and identity;
4. verifies resource state and health;
5. records cause, operator, timestamps and final status.

Do not modify the failed artifact in place. Rollback must preserve audit
evidence and follow the same protected production approval.
