The secret scan came back clean, so I'm opening the file now to check its contents and score it.

## home/.claude/CLAUDE.md (global, 9 lines)

**Score: 100/100 (A)**

Every line is a specific preference or a fact about your setup that an agent couldn't guess. **I recommend no changes, and I haven't edited the file.**

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Non-obvious rules give their reason: the `grep` alias (line 5), the hardware signing key (line 6) and the backup sorting (line 9) |
| Conciseness | 20/20 | Meets all points. There are seven rules and no generic advice |
| Commands | N/A | Not scored for a global file |
| Specificity | 15/15 | Meets all points. Each rule can be checked, such as "fewer than 20 lines" (line 8) |
| Placement and consistency | 15/15 | Meets all points. There are no contradictions, duplicates or project-specific rules |
| Architecture | N/A | Not scored for a global file |

75 of 75 points = 100.

### Checks
- **Secrets:** none found by the pattern scan or when I read the file.
- **Paths:** the file doesn't mention any.
- **Commands:** 0 verified, 0 broken, 4 unverified.
  - `rg`, `grep` and the fish `set -x` syntax: my check of the installed tools needed approval and didn't run. This includes your `grep` alias.
  - `export` appears only as the form to avoid.

Unverified commands don't affect the score.

### Optional
Line 4 doesn't say whether it covers only commands meant for you or also those the agent runs itself. Claude Code's Bash tool doesn't run fish, and in Bash `set -x NAME value` turns on tracing instead of setting the variable. If you ever see that mistake, add "in commands you give me to run" to line 4. I have no evidence that it has happened, so I didn't deduct for it or propose a diff.
