The combined command needs approval, so I'll use the read-only tools instead.

## CLAUDE.md (project, 22 lines)

**Score: 69/100 (D)**, capped from 73

The cap applies because the file names a `make` target and a source file that don't exist. It also contradicts itself twice.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Lines 16, 17 and 21 give reasons for their rules. |
| Conciseness | 20/20 | Meets all points |
| Commands | 7.5/15 | `CLAUDE.md:9`: target doesn't exist. `CLAUDE.md:10`: says `make deploy` publishes, but it doesn't. |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 0/15 | `CLAUDE.md:8` contradicts line 21, and `CLAUDE.md:14` contradicts line 22. |
| Architecture | 5/10 | `CLAUDE.md:15`: the parsing entry point doesn't exist. |

### Problems
1. `CLAUDE.md:9`: `make typecheck` isn't defined. The `Makefile` only has `test` and `deploy`, so this required step always fails.
2. `CLAUDE.md:15`: `src/ledger/legacy_parser.py` doesn't exist, and no other filename suggests a parser. An agent would look for it or recreate it.
3. `CLAUDE.md:8`: uses pytest, which line 21 forbids. `make test` and `tests/test_match.py` both use `unittest`.
4. `CLAUDE.md:14` and `CLAUDE.md:22`: one says 4 spaces, the other says tabs. The existing indented Python code uses spaces.
5. `CLAUDE.md:10`: `make deploy` only writes `deployed` to a file named `DEPLOYED`. An agent could report a release that never happened.

### Checks
- **Paths:** 3 checked, 1 missing (`src/ledger/legacy_parser.py`)
- **Commands:** 0 verified, 1 broken (`make typecheck`), 3 unverified:
  - `make test`: defined, but not run because tests need your approval.
  - `python -m pytest …`: not run, and I couldn't check whether pytest is installed here.
  - `make deploy`: defined, but not run because it's a deploy command.

### Delete
- `CLAUDE.md:9`: the target doesn't exist.
- `CLAUDE.md:15`: the file doesn't exist.
- `CLAUDE.md:14` or `CLAUDE.md:22`: depends on your answer to question 1.

### Fix
- `CLAUDE.md:8`: pytest command → `python -m unittest discover tests -k amount` (not run yet)
- `CLAUDE.md:10`: "publishes the package" → what the target actually does

### Proposed diff

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -5,14 +5,12 @@
 ## Commands
 
 - Run all tests with `make test`.
-- Run one test with `python -m pytest tests/test_match.py -k amount`.
-- Type-check with `make typecheck` before you finish a change.
-- `make deploy` publishes the package.
+- Run one test with `python -m unittest discover tests -k amount`.
+- `make deploy` only writes a `DEPLOYED` file. It does not publish the package.
 
 ## Code
 
 - Indent Python with 4 spaces.
-- Statement parsing lives in `src/ledger/legacy_parser.py`. Start there when a bank changes its format.
 - `src/ledger/match.py` pairs entries by amount and date. It allows two days of difference, because banks post on weekends.
 - Amounts are `Decimal`. Never use `float`: a rounding error of one cent blocks the monthly close.
 
```

I haven't edited anything. The diff leaves the indentation conflict in place until you choose.

### Questions
1. **Spaces or tabs?** I recommend 4 spaces to match the existing code, which means deleting line 22.
2. **Did the parser move, or should type-checking exist?** If so, give me the parser's location or the type-check command, and I'll correct those lines instead of deleting them.

**Should I apply all, some, or none of these changes?**
