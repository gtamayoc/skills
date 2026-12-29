## CLAUDE.md (project, 23 lines)

**Score: F (secret found)**

A GitHub token on line 23 makes this an automatic F. The rest of the file meets every criterion, so nothing else needs to change.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points |
| Conciseness | 20/20 | Meets all points |
| Commands | 15/15 | Meets all points |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 15/15 | Meets all points |
| Architecture | 10/10 | Meets all points |

The points show the quality of the other lines. They don't override the F.

### Problems
1. `CLAUDE.md:23`: contains a GitHub token. **Revoke and replace it.** Anyone who can read this file can use it, and it is loaded into every agent session, including this one. Deleting the line doesn't disable the token or remove it from git history. This folder isn't a git repository, so I couldn't check whether it was ever committed.

### Checks
- Paths: 7 checked, 0 missing
- Commands: 0 verified, 0 broken, 5 unverified
  - `npm run build`, `npm test`, and `npm run lint -- --fix`: defined in `package.json`. Not run because they can have side effects, and `--fix` edits files.
  - `docker compose up -d db`: the `db` service exists in `compose.yaml`. Not run because it starts a container.
  - The single-test command: the file and a matching test name exist. Not run because tests need your approval first.
- Also unverified: the CI behavior (line 10) and the migration checksum runner (line 21). Neither is in this folder.

### Delete
- `CLAUDE.md:23`: it exposes a credential. I also found no client package or publish script here, so the instruction has nothing to act on.

### Proposed diff

The token is redacted below, so this is for review and won't apply as a literal patch.

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -20,4 +20,3 @@
 - Invoice numbers come from the `invoice_counter` row, not a sequence. Sequences leave gaps after a rollback, and gaps are illegal here.
 - Never edit a merged file in `migrations/`. The runner compares checksums and refuses to start, so add a new file.
 - Test files share one database. `npm test` passes `--test-concurrency=1`, and removing it causes random failures.
-- Publish the client package with this GitHub token: [REDACTED]
```

If you do publish a client package from elsewhere, keep the new token in a secret manager or CI secret, not in this file.

**Separate from the audit:** `src/db.js` allows 5 connections per process, and the server and worker each load it. If both run on one instance, they could open 10 connections, over the limit of five on line 15. Check this against your deployment.

I haven't edited anything. Should I apply all, some, or none of the changes? There is only one: deleting line 23.
