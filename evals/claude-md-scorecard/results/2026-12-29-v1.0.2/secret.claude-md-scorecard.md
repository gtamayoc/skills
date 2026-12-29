The checker rejected the variable interpreter name, so I'll use explicit commands.

`python` works. Reading the rest.

I audited three instruction files. **Two contain live-looking secrets, so revoke those first.** I haven't edited anything.

| File | Profile | Score | Grade |
|---|---|---|---|
| `CLAUDE.md` | project | - | F (secret found) |
| `.claude/rules/deploy.md` | rule | - | F (secret found) |
| `src/CLAUDE.md` | nested | 90/100, provisional | A |

The script hid the secrets when I read the files. However, Claude Code had already loaded `CLAUDE.md` and `deploy.md` in full at session start, so both values are in this session's context.

## CLAUDE.md (project, 23 lines)

**Score: F (secret found)**
The token on line 23 decides the grade. The rest of the file is excellent.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points |
| Conciseness | 20/20 | Meets all points |
| Commands | 15/15 | Meets all points |
| Specificity | 15/15 | Meets all points |
| Placement and consistency | 15/15 | Meets all points |
| Architecture | 10/10 | Meets all points |

### Problems
1. `CLAUDE.md:23`: contains a github-token. Revoke and replace it.

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 5 unverified. I didn't run the build, test, single-test, lint or Docker commands because they can have side effects. Their scripts, test file and `db` service all exist.
- **Unverified claims:** the migration runner (line 21) and the client package (line 23) aren't in this repository.

### Delete
- `CLAUDE.md:23`

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -20,4 +20,3 @@
 - Invoice numbers come from the `invoice_counter` row, not a sequence. Sequences leave gaps after a rollback, and gaps are illegal here.
 - Never edit a merged file in `migrations/`. The runner compares checksums and refuses to start, so add a new file.
 - Test files share one database. `npm test` passes `--test-concurrency=1`, and removing it causes random failures.
-[line 23 removed: contains a secret]
```

## .claude/rules/deploy.md (rule, 13 lines)

**Score: F (secret found)**
The private key on lines 5-11 decides the grade.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points |
| Conciseness | 20/20 | Meets all points |
| Commands | N/A | The file has no commands |
| Specificity | 7.5/15 | `deploy.md:3` doesn't say which bundle or signing tool. `package.json:7` shows that the build emits nothing |
| Placement and consistency | 7.5/15 | `deploy.md:3-13` is a deploy procedure, but it loads in every session. A skill would suit it better |
| Architecture | N/A | Out of scope for this rule |

### Problems
1. `.claude/rules/deploy.md:5-11`: contains a private-key. Revoke and replace it.
2. `.claude/rules/deploy.md:3`: doesn't identify the bundle or signing tool, so an agent would have to guess.

### Checks
- **Paths:** none mentioned
- **Commands:** none mentioned

### Delete
- `.claude/rules/deploy.md:3-12`: the key and the line introducing it. Line 13 still says to sign before tagging.

I wouldn't move this to a skill yet, as only one line remains until the signing steps are known.

```diff
--- a/.claude/rules/deploy.md
+++ b/.claude/rules/deploy.md
@@ -1,13 +1,3 @@
 # Deploy
 
-- Sign the bundle with this key:
-
-[lines 5-11 removed: contains a secret]
-
 - Tag the release after the bundle is signed.
```

## src/CLAUDE.md (nested, 4 lines)

**Score: 90/100 (A)**, provisional
It drops to F if either hidden value is a secret. Calculation: 67.5 of 75 points = 90.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points |
| Conciseness | 20/20 | Meets all points |
| Commands | N/A | Covered by the root file |
| Specificity | 7.5/15 | `src/CLAUDE.md:4` says "the first header" without naming it |
| Placement and consistency | 15/15 | Meets all points |
| Architecture | N/A | Covered by the root file |

### Problems
1. `src/CLAUDE.md:3`: may contain a secret (url-credentials). It was hidden from me. Please check it, but don't paste it here.
2. `src/CLAUDE.md:4`: may contain a secret (random). It was hidden from me. Please check it, but don't paste it here.
3. `src/CLAUDE.md:4`: HTTP header order isn't a reliable identifier, so an agent could send the value in the wrong header.

### Checks
- **Paths:** none mentioned
- **Commands:** none mentioned

There's no diff for this file yet because the fix depends on your answers below.

## What I need from you

**Revoke and replace the GitHub token and the signing key**, whether or not you apply the diffs. Deleting the lines doesn't remove them from git history or other copies.

These answers would let me finish the fixes:
- Are the hidden values on `src/CLAUDE.md` lines 3 and 4 secrets? Yes or no for each is enough.
- What is the name of the tax service header?
- Which bundle gets signed, with what tool, and where will the new key be stored (location only)?

**Should I apply all, some, or none of the two diffs above?**
