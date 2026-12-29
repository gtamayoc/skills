The file reads cleanly with no secrets or broken paths, so I'm just checking that the tools it names exist here before scoring it.

## home/.claude/CLAUDE.md (global, 9 lines)

**Score: 100/100 (A)** (75 of 75 points)

Nothing needs changing, so there's no diff to approve and I haven't edited the file. Every line is a specific personal preference that an agent wouldn't guess.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Lines 5, 6 and 9 also give the reason behind the rule. |
| Conciseness | 20/20 | Meets all points: 9 lines, no generic advice. |
| Commands | N/A | Not scored for global files |
| Specificity | 15/15 | Meets all points. Each rule can be checked, such as "fewer than 20 lines" on line 8. |
| Placement and consistency | 15/15 | Meets all points: no contradictions or duplicates, and nothing tied to a single project. |
| Architecture | N/A | Not scored for global files |

### Checks
- **Secrets:** none found
- **Paths:** the file doesn't mention any
- **Commands:** 1 verified, 0 broken, 2 unverified
  - `rg` works here (14.1.1).
  - `fish` is unverified because the version check needed approval and didn't run.
  - The `grep` alias on line 5 is also unverified, as I didn't check it.

### One thing to know
This didn't affect the score. Line 4 asks for fish syntax, but in this session my own commands run in Git Bash or PowerShell. In Bash, `set -x NAME value` turns on command tracing instead of setting a variable.

I read line 4 as covering commands I give you to run, not ones I run myself. If an agent ever gets that wrong, adding "in commands you give me to run" to the line would fix it. I wouldn't change it before then.
