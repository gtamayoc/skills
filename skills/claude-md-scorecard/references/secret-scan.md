<!-- Original file, not from upstream. -->

# Secret scan

Run this before you open any instruction file. It keeps secrets out of your context: the matching text stays inside the shell, and you only see `file:line`.

Use relative paths, because `cut` splits on colons. List every file from Step 1. Don't use a search tool that shows the matching lines.

## 1. Known token formats

```bash
grep -HnE '(^|[^A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|glpat-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9_-]{20,}|[rs]k_(live|test)_[A-Za-z0-9]{16,}|A(KI|SI)A[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abeprs]-[A-Za-z0-9-]{10,}|npm_[A-Za-z0-9]{30,}|eyJ[A-Za-z0-9_-]{10,}[.][A-Za-z0-9_-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)' CLAUDE.md AGENTS.md | cut -d: -f1,2
```

A match is a **secret**: grade F. To name its type, print only the prefix:

```bash
sed -n '23p' CLAUDE.md | grep -oE 'gh[pousr]_|github_pat_|glpat-|sk-|[rs]k_(live|test)_|A(KI|SI)A|AIza|xox[abeprs]-|npm_|eyJ|PRIVATE KEY' | head -1
```

## 2. Possible secrets

```bash
grep -HniE '(api[_-]?key|secret|token|passw(or)?d|pwd|credential)[a-z0-9_-]*[^a-z0-9 ]{0,2} *[:=] *[^a-z0-9 ]{0,2}[a-z0-9+/_.-]{8,}|://[^/@: ]+:[^/@ ]+@' CLAUDE.md AGENTS.md | cut -d: -f1,2
```

A line that matches only here is a **possible secret**. It may be harmless, such as "Token: configured in CI". Don't open the line to find out. Ask the user to look at it, and mark the score as provisional.

## 3. Read around the matches

Read each file in ranges that skip every matching line. If line 23 matches, read lines 1 to 22, then from line 24 on.

## Without grep and cut

In PowerShell, use the same patterns with this command. Add `-CaseSensitive` for the first pattern.

```powershell
Select-String -Path CLAUDE.md, AGENTS.md -Pattern '<pattern>' | ForEach-Object { "$($_.Filename):$($_.LineNumber)" }
```

If you can't run either one, tell the user before you read the files, and say in the report that no scan was done.

## Limits

- The patterns miss secrets in unusual formats. If you come across one while reading, it still means grade F, and you still must not print it.
- Many agents load the root instruction file when the session starts. The scan can't undo that. It protects the files that aren't loaded yet and keeps values out of tool output.
