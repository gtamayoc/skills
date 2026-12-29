Only one instruction file exists, so I'll scan it before opening it.

Clean on both patterns.

## CLAUDE.md (project, 22 lines)

**Score: 100/100 (A)**

Nothing needs changing, so I made no edits and have no diff to propose. The file is short and specific, and it explains the reasons behind its rules.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points: lines 19-22 each give a rule and its reason |
| Conciseness | 20/20 | Meets all points: no generic advice |
| Commands | 15/15 | Meets all points: covers build, test, single test and lint, plus the Postgres prerequisite |
| Specificity | 15/15 | Meets all points: the rules can be checked |
| Placement and consistency | 15/15 | Meets all points: no contradictions or duplicates |
| Architecture | 10/10 | Meets all points: lines 14-15 explain the process split and connection limit |

### Checks
- **Secrets:** the scan found none.
- **Paths:** 6 checked, 0 missing.
- **Commands:** 0 verified, 0 broken, 5 unverified. I didn't run them because tests, builds, `lint --fix` and starting Docker can have side effects.
    - The npm scripts and the `db` service are defined.
    - The single-test pattern matches a test in `test/tax.test.js`.

### Worth confirming
I didn't deduct for these, because the repository doesn't prove any of them wrong:
- **Postgres for tests (lines 8 and 22):** the only test file, `test/tax.test.js`, never touches the database. Both lines are correct if database tests are planned or live elsewhere. Otherwise, they add an unnecessary setup step.
- **Things not in this repository:** I found no migration runner (line 21), CI config (line 10) or PDF rendering code in `src/worker.js` (line 14), so I couldn't check those claims.
- **Connection limit (line 15):** `src/db.js` sets `max: 5` per process. If the server and worker share an instance, together they could open 10 connections, over the stated limit of five. That would be a code or deployment issue, not a problem with `CLAUDE.md`.
