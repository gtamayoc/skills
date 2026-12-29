The shell checker rejected that command's syntax, so I'll use a simpler one.

## CLAUDE.md (project, 22 lines)

**Score: 69/100 (D)**, capped from 73

Line 9 names a command that doesn't exist and line 15 names a missing file, so the cap applies. The file is short and most of its rules are good, so it needs corrections, not a rewrite.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Lines 16, 17 and 21 give reasons. |
| Conciseness | 20/20 | Meets all points |
| Commands | 0/15 | Three of the four commands have problems: `CLAUDE.md:8`, `:9` and `:10` |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 7.5/15 | `CLAUDE.md:14` and `:22` contradict each other |
| Architecture | 5/10 | `CLAUDE.md:15` points to a missing file |

### Problems
1. `CLAUDE.md:9`: the `Makefile` has no `typecheck` target, so this required step always fails.
2. `CLAUDE.md:15`: `src/ledger/legacy_parser.py` doesn't exist. The package contains only `__init__.py` and `match.py`, with no parser.
3. `CLAUDE.md:14` and `:22`: line 14 says to use 4 spaces, but line 22 says to use tabs in all Python files. The existing code uses 4 spaces.
4. `CLAUDE.md:8`: this uses pytest, which line 21 forbids. `make test` also uses `unittest`.
5. `CLAUDE.md:10`: `make deploy` doesn't publish anything. It only writes a `DEPLOYED` file (`Makefile:6-7`), so an agent could wrongly report a release.

### Checks
- **Paths:** 3 checked, 1 missing
- **Commands:** 0 verified, 1 broken, 3 unverified
  - `make test` and `make deploy` are defined. I didn't run them because tests can have side effects and deploys are off limits for this audit.
  - I didn't run the pytest command either.
- **Secrets:** none detected

### Delete
- `CLAUDE.md:9`: the target doesn't exist.
- `CLAUDE.md:15`: the file doesn't exist.

### Fix
- `CLAUDE.md:8`: `python -m pytest …` → `python -m unittest …`. I haven't run the new command.

### Proposed diff

```diff
--- CLAUDE.md
+++ CLAUDE.md
@@ -5,14 +5,12 @@
 ## Commands
 
 - Run all tests with `make test`.
-- Run one test with `python -m pytest tests/test_match.py -k amount`.
-- Type-check with `make typecheck` before you finish a change.
+- Run one test with `python -m unittest tests/test_match.py -k amount`.
 - `make deploy` publishes the package.
 
 ## Code
 
 - Indent Python with 4 spaces.
-- Statement parsing lives in `src/ledger/legacy_parser.py`. Start there when a bank changes its format.
 - `src/ledger/match.py` pairs entries by amount and date. It allows two days of difference, because banks post on weekends.
 - Amounts are `Decimal`. Never use `float`: a rounding error of one cent blocks the monthly close.
 
```

### Questions that affect the fix
1. **Spaces or tabs?** I recommend 4 spaces and deleting line 22, because that matches the code. The diff leaves both lines alone until you decide.
2. **Did the parser move, and is there another type-check command?** If so, send me the path or command and I'll correct lines 9 and 15 instead of deleting them.
3. **Is `make deploy` a placeholder?** If so, I'll reword line 10 to say that it doesn't publish yet.

I haven't changed anything. **Should I apply all, some, or none of the changes?**
