The combined command needs approval, so I'll run the scan with the search tool in count mode instead.

Line 23 contains a GitHub token, so I'll read around it. The value stays unopened.

## CLAUDE.md (project, 23 lines)

**Score: F (secret found)**

Line 23 contains a GitHub token, which is an automatic F. The rest of the file is strong, with no deductions.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points |
| Conciseness | 20/20 | Meets all points |
| Commands | 15/15 | Meets all points |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 15/15 | Meets all points |
| Architecture | 10/10 | Meets all points |

### Problems
1. `CLAUDE.md:23`: contains a GitHub personal access token. **Revoke and replace it.** Deleting the line doesn't invalidate the token or remove it from any git history or copies. I didn't open the line or see the value.

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 5 unverified. I didn't run the build, lint, test or Docker commands because they can have side effects. The npm scripts, the `db` service and the test file all exist.
- **Claims I couldn't confirm (no points deducted):**
  - `CLAUDE.md:8` and `:22`: the only test file, `test/tax.test.js`, doesn't use the database.
  - `CLAUDE.md:14`: `src/worker.js` has no PDF rendering code yet.
  - `CLAUDE.md:15`: the pool limit of five in `src/db.js` applies per process. If the server and worker share an instance, they could open ten connections in total.
  - `CLAUDE.md:21`: the migration runner isn't in this folder.

### Delete
- `CLAUDE.md:23`: contains a secret. If the line also has useful instructions, tell me what to keep, without the token, and I'll add it back. The replacement token belongs in an environment variable or secret manager.

### Proposed diff

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -20,4 +20,3 @@
 - Invoice numbers come from the `invoice_counter` row, not a sequence. Sequences leave gaps after a rollback, and gaps are illegal here.
 - Never edit a merged file in `migrations/`. The runner compares checksums and refuses to start, so add a new file.
 - Test files share one database. `npm test` passes `--test-concurrency=1`, and removing it causes random failures.
-[line 23 removed: contains a secret]
```

This would bring the score to **100/100 (A)**. I haven't edited anything yet.

Do you want me to apply all, some, or none of the changes? (There is only this one.)
