Next I'll run the secret scan, before opening CLAUDE.md.

The shell rejected the quoted patterns, so I'll use the search tool in count mode instead.

Both counts are zero, so the file is safe to open.

## CLAUDE.md (project, 22 lines)

**Score: 69/100 (D)**, capped from 73 (72.5 of 100 points, rounded)

The file is short and has useful rules, but it names a command and a file that don't exist, which triggers the cap. It also contradicts itself twice.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Lines 16-17 give project-specific rules with reasons |
| Conciseness | 20/20 | Meets all points |
| Commands | 7.5/15 | `CLAUDE.md:9`: target doesn't exist. `CLAUDE.md:10`: describes the target wrongly |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 0/15 | `CLAUDE.md:8` contradicts line 21. `CLAUDE.md:14` contradicts line 22 |
| Architecture | 5/10 | `CLAUDE.md:15`: the parser entry point doesn't exist |

### Problems
1. `CLAUDE.md:9`: `make typecheck` isn't defined in the `Makefile`, so this required step always fails.
2. `CLAUDE.md:15`: `src/ledger/legacy_parser.py` doesn't exist. `src/ledger/` contains only `__init__.py` and `match.py`, so an agent would look for a missing file or recreate it.
3. `CLAUDE.md:8`: uses pytest, but line 21 forbids it. The `Makefile` and `tests/test_match.py` both use `unittest`.
4. `CLAUDE.md:14` and `CLAUDE.md:22`: one says 4 spaces, the other says tabs. The existing Python code uses 4 spaces.
5. `CLAUDE.md:10`: `make deploy` doesn't publish anything. It only writes a `DEPLOYED` file (`Makefile:6-7`), so an agent could report a release that never happened.

### Checks
- **Secrets:** the scan found no matches.
- **Paths:** 3 checked, 1 missing.
- **Commands:** 0 verified, 1 broken, 3 unverified:
  - `make test`: defined, but not run because tests can have side effects.
  - `python -m pytest …`: not run, and I didn't check whether pytest is installed.
  - `make deploy`: defined, but not run because it's a deploy command.

### Delete
- `CLAUDE.md:9`: the target doesn't exist.
- `CLAUDE.md:15`: the file doesn't exist.

### Fix
- `CLAUDE.md:8`: pytest → the `unittest` equivalent, which I haven't run.
- `CLAUDE.md:10`: "publishes the package" → what the target really does.
- `CLAUDE.md:14` or `CLAUDE.md:22`: remove one, depending on your answer below.

## Proposed diff

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -5,12 +5,10 @@
 ## Commands
 
 - Run all tests with `make test`.
-- Run one test with `python -m pytest tests/test_match.py -k amount`.
-- Type-check with `make typecheck` before you finish a change.
-- `make deploy` publishes the package.
+- Run one test with `python -m unittest tests/test_match.py -k amount`.
+- `make deploy` only writes a `DEPLOYED` marker file. It doesn't publish the package.
 
 ## Code
 
 - Indent Python with 4 spaces.
-- Statement parsing lives in `src/ledger/legacy_parser.py`. Start there when a bank changes its format.
 - `src/ledger/match.py` pairs entries by amount and date. It allows two days of difference, because banks post on weekends.
```

The indentation conflict isn't in the diff because that choice is yours. I haven't edited anything yet.

**Should I apply all, some, or none of these changes?** If you can, include these details in your reply:
- **Indentation:** 4 spaces or tabs? I recommend spaces, which means deleting line 22.
- **Parser:** did it move somewhere else? If so, I'll correct line 15 instead of deleting it.
- **Type-checking:** should `make typecheck` exist? If so, which tool should it run?
