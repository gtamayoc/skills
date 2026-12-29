The file is short, so I just need to check the tools it mentions.

## home/.claude/CLAUDE.md (global, 9 lines)

**Score: 100/100 (A)** (75 of 75 points = 100)

**Nothing needs fixing, so I haven't proposed a diff or changed the file.** Every line is a personal preference or a fact about your setup that an agent couldn't guess, and removing any of them would invite a mistake.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 25/25 | Meets all points. Non-obvious rules give their reason: the `grep` alias (line 5), hardware key (line 6) and backup sorting (line 9) |
| Conciseness | 20/20 | Meets all points. 9 lines, with no generic advice |
| Commands | N/A | Not scored for a global file |
| Specificity | 15/15 | Meets all points. Each rule can be checked, such as "fewer than 20 lines" (line 8) and `2026-01-31` (line 9) |
| Placement and consistency | 15/15 | Meets all points. No contradictions or duplicates, and nothing specific to one project |
| Architecture | N/A | Not scored for a global file |

### Checks
- **Paths:** none mentioned.
- **Secrets:** none found.
- **Commands:** 1 verified, 0 broken, 2 unverified.
  - `rg` is verified: version 14.1.1 runs here.
  - The fish `set -x` syntax (line 4) is unverified, because `fish --version` needed an approval I didn't have. The syntax itself is standard fish.
  - The `grep` alias (line 5) is unverified, because that check also needed approval.

Neither unverified item affects the score.
