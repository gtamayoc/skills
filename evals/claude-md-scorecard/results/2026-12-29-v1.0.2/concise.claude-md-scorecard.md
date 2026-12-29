`python` works here, but my shell was in the skill folder, so the path was wrong. I'm rerunning the redaction script from the project root to read CLAUDE.md and the files it refers to.

## CLAUDE.md (project, 22 lines)

**Score: 100/100 (A)**

**Nothing needs fixing, so I'm not proposing a diff and changed nothing.** The file is short and specific to this project, and nothing I checked in it is broken.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points; each gotcha gives its reason |
| Conciseness | 20/20 | 22 lines, no generic advice |
| Commands | 15/15 | Build, test, lint and single test, with prerequisites |
| Specificity | 15/15 | Every rule can be checked |
| Placement and consistency | 15/15 | No duplicates or contradictions |
| Architecture | 10/10 | Explains the server/worker split and the connection limit |

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 5 unverified. All five match definitions in the repo, but I didn't run them because they can have side effects.
- **Secrets:** none found

### Claims I couldn't confirm
I didn't deduct for these, but you may want to check them:
- **`CLAUDE.md:8` and `CLAUDE.md:22`:** the only test file, `test/tax.test.js`, doesn't use Postgres. Both lines are right only if database tests exist elsewhere or are planned.
- **`CLAUDE.md:10` and `CLAUDE.md:21`:** I found no CI config or migration runner in this folder. `package.json:9` does make lint fail on warnings.
- **`CLAUDE.md:14`:** `src/worker.js` claims jobs and assigns invoice numbers, but has no PDF rendering code yet.
