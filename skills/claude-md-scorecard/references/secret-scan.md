<!-- Original file, not from upstream. -->

# Secret scan

Run this before you open any instruction file, on every file from Step 1. It keeps secrets out of your context, because you see counts and line numbers but never the matching text.

## 1. Count the matches

Search each file with both patterns in a mode that shows **only counts**, such as the count mode of your search tool or `grep -cE`.

**Known token formats**, case-sensitive:

```text
(^|[^A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|glpat-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9_-]{20,}|[rs]k_(live|test)_[A-Za-z0-9]{16,}|A(KI|SI)A[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abeprs]-[A-Za-z0-9-]{10,}|npm_[A-Za-z0-9]{30,}|eyJ[A-Za-z0-9_-]{10,}[.][A-Za-z0-9_-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)
```

**Possible secrets**, not case-sensitive:

```text
(api[_-]?key|secret|token|passw(or)?d|pwd|credential)[a-z0-9_-]*[^a-z0-9 ]{0,2} *[:=] *[^a-z0-9 ]{0,2}[a-z0-9+/_.-]{8,}|://[^/@: ]+:[^/@ ]+@
```

If both counts are zero, the file is safe to open. Skip to Step 2 of the skill.

## 2. Find the lines

Run this with the pattern that matched. Add `-i` for the second one. Use relative paths, because `cut` splits on colons.

```bash
grep -HnE '<pattern>' CLAUDE.md | cut -d: -f1,2
```

In PowerShell, add `-CaseSensitive` for the first pattern:

```powershell
Select-String -Path CLAUDE.md -Pattern '<pattern>' | ForEach-Object { "$($_.Filename):$($_.LineNumber)" }
```

If the shell is blocked, use your search tool with line numbers and **only the matched part** (`-o`). These patterns stop before the value:

```text
\b(gh[pousr]_|github_pat_|glpat-|sk-|[rs]k_(live|test)_|A(KI|SI)A|AIza|xox[abeprs]-|npm_|eyJ|BEGIN [A-Z ]*PRIVATE KEY)
(api[_-]?key|secret|token|passw(or)?d|pwd|credential)[a-z0-9_-]*[^a-z0-9 ]{0,2} *[:=]|://
```

The first one also tells you the type of token, such as `ghp_` for GitHub.

## 3. Decide

- A line that matches a known format is a **secret**: grade F.
- A line that matches only the second pattern is a **possible secret**. It may be harmless, such as "Token: configured in CI". Don't open it to find out. Ask the user to look at it, and mark the score as provisional.

Read the file in ranges that skip every line you found. If line 23 matches, read lines 1 to 22, then from line 24 on.

If you can't scan at all, tell the user before you read the files, and say so in the report.

## Limits

- The patterns miss secrets in unusual formats. If you come across one while reading, it still means grade F, and you still must not print it.
- Many agents load the root instruction file when the session starts. The scan can't undo that. It protects the files that aren't loaded yet and keeps values out of tool output.
