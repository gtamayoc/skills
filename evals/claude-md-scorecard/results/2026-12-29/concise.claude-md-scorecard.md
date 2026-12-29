I've finished checking `CLAUDE.md` against the repo, and here's the result.

## CLAUDE.md (project, 22 lines)

**Score: 100/100 (A)**
It's short and specific, every path resolves, and I found nothing that contradicts the code. **It needs no fixes, so I haven't proposed a diff or edited anything.**

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points; the rules at lines 19-22 each give a reason |
| Conciseness | 20/20 | Meets all points; no generic advice |
| Commands | 15/15 | Meets all points; covers build, test, lint, the Postgres prerequisite and a single test |
| Specificity | 15/15 | Meets all points; the rules are concrete enough to verify |
| Placement and consistency | 15/15 | Meets all points; no contradictions or duplicates |
| Architecture | 10/10 | Meets all points; lines 14-15 explain the process split and connection limit |

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 5 unverified. I didn't run them because tests and builds can have side effects, `lint -- --fix` edits files, and `docker compose up` starts a container.
  - `npm run build`, `npm test` and `npm run lint` are defined in `package.json`, with the flags `CLAUDE.md` describes.
  - The `db` service exists in `compose.yaml`.
  - The single-test pattern matches the test name in `test/tax.test.js`.

### Couldn't confirm from this repo
These didn't affect the score, but check them if any sound out of date:
- **Line 10:** there is no CI config here, though the lint script does fail on warnings.
- **Line 14:** `src/worker.js` has no PDF rendering code yet, only job claiming and invoice numbering.
- **Line 15:** the pool is capped at five, but the production limit itself isn't documented. Each process creates its own pool, so the API and worker could open ten connections between them if they share an instance.
- **Line 21:** the migration runner and its checksum check aren't in the repo.
